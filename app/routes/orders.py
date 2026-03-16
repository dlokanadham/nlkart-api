from datetime import datetime, timezone
from flask import request, g
from flask_restx import Namespace, Resource, fields
from sqlalchemy import text
from app.database import get_db
from app.models.order import Order, OrderItem
from app.models.cart import CartItem
from app.models.product import Product
from app.models.user import User
from app.models.notification import Notification
from app.middleware.auth import role_required

api = Namespace('orders', description='Order operations')

order_model = api.model('CreateOrder', {
    'shippingAddress': fields.String(required=True, description='Shipping address')
})


@api.route('')
class OrderList(Resource):
    @api.doc(security='basicAuth')
    @role_required('EndUser', 'SupportAgent', 'Administrator')
    def get(self):
        """Get orders - all orders for SupportAgent/Admin, own orders for EndUser"""
        db = get_db()
        try:
            role_name = g.current_user.role.RoleName if g.current_user.role else ''
            if role_name in ('SupportAgent', 'Administrator'):
                orders = db.query(Order).order_by(Order.CreatedAt.desc()).all()
            else:
                orders = db.query(Order).filter(
                    Order.UserId == g.current_user.UserId
                ).order_by(Order.CreatedAt.desc()).all()

            return {
                'success': True,
                'data': [o.to_dict() for o in orders]
            }, 200
        finally:
            db.close()

    @api.doc(security='basicAuth')
    @api.expect(order_model)
    @role_required('EndUser')
    def post(self):
        """Place an order from cart items (deducts from wallet)"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        shipping_address = data.get('shippingAddress', '').strip()
        if not shipping_address:
            return {'success': False, 'message': 'Shipping address is required'}, 400

        db = get_db()
        try:
            # Get cart items
            cart_items = db.query(CartItem).filter(
                CartItem.UserId == g.current_user.UserId
            ).all()

            if not cart_items:
                return {'success': False, 'message': 'Cart is empty'}, 400

            # Calculate total and validate stock
            total_amount = 0
            order_items_data = []

            for cart_item in cart_items:
                product = db.query(Product).filter(
                    Product.ProductId == cart_item.ProductId
                ).first()

                if not product:
                    return {'success': False, 'message': f'Product {cart_item.ProductId} not found'}, 400

                if product.ApprovalStatus != 'Approved':
                    return {'success': False, 'message': f'Product "{product.Name}" is no longer available'}, 400

                if product.Stock < cart_item.Quantity:
                    return {
                        'success': False,
                        'message': f'Insufficient stock for "{product.Name}". Available: {product.Stock}'
                    }, 400

                item_total = float(product.Price) * cart_item.Quantity
                total_amount += item_total
                order_items_data.append({
                    'product': product,
                    'quantity': cart_item.Quantity,
                    'unit_price': float(product.Price)
                })

            # Check wallet balance
            user = db.query(User).filter(User.UserId == g.current_user.UserId).first()
            wallet_balance = float(user.WalletBalance) if user.WalletBalance else 0

            if wallet_balance < total_amount:
                return {
                    'success': False,
                    'message': f'Insufficient wallet balance. Required: {total_amount:.2f}, Available: {wallet_balance:.2f}'
                }, 400

            # Create order
            now = datetime.now(timezone.utc)
            order = Order(
                UserId=g.current_user.UserId,
                TotalAmount=round(total_amount, 2),
                DiscountAmount=0,
                OrderStatus='Placed',
                ShippingAddress=shipping_address,
                CreatedAt=now
            )
            db.add(order)
            db.flush()  # Get OrderId

            # Create order items and reduce stock
            for item_data in order_items_data:
                order_item = OrderItem(
                    OrderId=order.OrderId,
                    ProductId=item_data['product'].ProductId,
                    Quantity=item_data['quantity'],
                    UnitPrice=item_data['unit_price']
                )
                db.add(order_item)

                # Reduce stock
                item_data['product'].Stock -= item_data['quantity']

            # Deduct from wallet
            new_balance = wallet_balance - total_amount
            user.WalletBalance = round(new_balance, 2)

            # Create transaction record
            db.execute(
                text("""
                    INSERT INTO Transactions (UserId, OrderId, Amount, Type, BalanceAfter, CreatedAt)
                    VALUES (:user_id, :order_id, :amount, 'Debit', :balance_after, :created_at)
                """),
                {
                    'user_id': g.current_user.UserId,
                    'order_id': order.OrderId,
                    'amount': round(total_amount, 2),
                    'balance_after': round(new_balance, 2),
                    'created_at': now
                }
            )

            # Create notification
            notification = Notification(
                UserId=g.current_user.UserId,
                Title='Order Placed Successfully',
                Message=f'Your order #{order.OrderId} for Rs.{total_amount:.2f} has been placed.',
                IsRead=False,
                CreatedAt=now
            )
            db.add(notification)

            # Clear cart
            for cart_item in cart_items:
                db.delete(cart_item)

            db.commit()
            db.refresh(order)

            return {
                'success': True,
                'message': 'Order placed successfully',
                'data': order.to_dict()
            }, 201
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()


@api.route('/<int:order_id>')
class OrderDetail(Resource):
    @api.doc(security='basicAuth')
    @role_required('EndUser')
    def get(self, order_id):
        """Get a specific order by ID"""
        db = get_db()
        try:
            order = db.query(Order).filter(
                Order.OrderId == order_id,
                Order.UserId == g.current_user.UserId
            ).first()

            if not order:
                return {'success': False, 'message': 'Order not found'}, 404

            return {
                'success': True,
                'data': order.to_dict()
            }, 200
        finally:
            db.close()
