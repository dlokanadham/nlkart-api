from datetime import datetime, timezone
from flask import request, g
from flask_restx import Namespace, Resource, fields
from app.database import get_db
from app.models.cart import CartItem
from app.models.product import Product
from app.middleware.auth import role_required

api = Namespace('cart', description='Shopping cart operations')

cart_item_model = api.model('CartItemInput', {
    'productId': fields.Integer(required=True, description='Product ID'),
    'quantity': fields.Integer(required=False, default=1, description='Quantity')
})

update_cart_model = api.model('UpdateCartItem', {
    'quantity': fields.Integer(required=True, description='New quantity')
})


@api.route('')
class CartList(Resource):
    @api.doc(security='basicAuth')
    @role_required('EndUser')
    def get(self):
        """Get all cart items for the current user"""
        db = get_db()
        try:
            items = db.query(CartItem).filter(
                CartItem.UserId == g.current_user.UserId
            ).all()

            total = sum(
                float(item.product.Price) * item.Quantity
                for item in items if item.product
            )

            return {
                'success': True,
                'data': {
                    'items': [item.to_dict() for item in items],
                    'totalAmount': round(total, 2),
                    'itemCount': len(items)
                }
            }, 200
        finally:
            db.close()

    @api.doc(security='basicAuth')
    @api.expect(cart_item_model)
    @role_required('EndUser')
    def post(self):
        """Add a product to the cart"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        product_id = data.get('productId')
        quantity = data.get('quantity', 1)

        if not product_id:
            return {'success': False, 'message': 'productId is required'}, 400
        if quantity < 1:
            return {'success': False, 'message': 'Quantity must be at least 1'}, 400

        db = get_db()
        try:
            # Check product exists and is approved
            product = db.query(Product).filter(
                Product.ProductId == product_id,
                Product.ApprovalStatus == 'Approved'
            ).first()

            if not product:
                return {'success': False, 'message': 'Product not found or not approved'}, 404

            if product.Stock < quantity:
                return {'success': False, 'message': 'Not enough stock available'}, 400

            # Check if already in cart
            existing = db.query(CartItem).filter(
                CartItem.UserId == g.current_user.UserId,
                CartItem.ProductId == product_id
            ).first()

            if existing:
                existing.Quantity += quantity
                db.commit()
                db.refresh(existing)
                return {
                    'success': True,
                    'message': 'Cart updated',
                    'data': existing.to_dict()
                }, 200

            # Add new cart item
            cart_item = CartItem(
                UserId=g.current_user.UserId,
                ProductId=product_id,
                Quantity=quantity,
                AddedAt=datetime.now(timezone.utc)
            )
            db.add(cart_item)
            db.commit()
            db.refresh(cart_item)

            return {
                'success': True,
                'message': 'Product added to cart',
                'data': cart_item.to_dict()
            }, 201
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()


@api.route('/<int:cart_item_id>')
class CartItemResource(Resource):
    @api.doc(security='basicAuth')
    @api.expect(update_cart_model)
    @role_required('EndUser')
    def put(self, cart_item_id):
        """Update cart item quantity"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        quantity = data.get('quantity')
        if quantity is None or quantity < 1:
            return {'success': False, 'message': 'Quantity must be at least 1'}, 400

        db = get_db()
        try:
            cart_item = db.query(CartItem).filter(
                CartItem.CartItemId == cart_item_id,
                CartItem.UserId == g.current_user.UserId
            ).first()

            if not cart_item:
                return {'success': False, 'message': 'Cart item not found'}, 404

            # Check stock
            product = db.query(Product).filter(Product.ProductId == cart_item.ProductId).first()
            if product and product.Stock < quantity:
                return {'success': False, 'message': 'Not enough stock available'}, 400

            cart_item.Quantity = quantity
            db.commit()
            db.refresh(cart_item)

            return {
                'success': True,
                'message': 'Cart item updated',
                'data': cart_item.to_dict()
            }, 200
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()

    @api.doc(security='basicAuth')
    @role_required('EndUser')
    def delete(self, cart_item_id):
        """Remove an item from the cart"""
        db = get_db()
        try:
            cart_item = db.query(CartItem).filter(
                CartItem.CartItemId == cart_item_id,
                CartItem.UserId == g.current_user.UserId
            ).first()

            if not cart_item:
                return {'success': False, 'message': 'Cart item not found'}, 404

            db.delete(cart_item)
            db.commit()

            return {
                'success': True,
                'message': 'Cart item removed'
            }, 200
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()
