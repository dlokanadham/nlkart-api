from datetime import datetime, timezone
from flask import request, g
from flask_restx import Namespace, Resource, fields
from app.database import get_db
from app.models.product import Product
from app.middleware.auth import role_required

api = Namespace('dealer', description='Dealer product management')

product_model = api.model('DealerProduct', {
    'categoryId': fields.Integer(required=True, description='Category ID'),
    'name': fields.String(required=True, description='Product name'),
    'description': fields.String(required=False, description='Product description'),
    'price': fields.Float(required=True, description='Selling price'),
    'originalPrice': fields.Float(required=True, description='Original/MRP price'),
    'imageUrl': fields.String(required=False, description='Product image URL'),
    'stock': fields.Integer(required=True, description='Stock quantity')
})


@api.route('/products')
class DealerProductList(Resource):
    @api.doc(security='basicAuth')
    @role_required('Dealer')
    def get(self):
        """Get all products for the current dealer"""
        db = get_db()
        try:
            products = db.query(Product).filter(
                Product.DealerId == g.current_user.UserId
            ).order_by(Product.CreatedAt.desc()).all()

            return {
                'success': True,
                'data': [p.to_dict() for p in products]
            }, 200
        finally:
            db.close()

    @api.doc(security='basicAuth')
    @api.expect(product_model)
    @role_required('Dealer')
    def post(self):
        """Add a new product (goes to Pending status)"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        name = data.get('name', '').strip()
        category_id = data.get('categoryId')
        price = data.get('price')
        original_price = data.get('originalPrice')
        stock = data.get('stock', 0)

        if not name:
            return {'success': False, 'message': 'Product name is required'}, 400
        if not category_id:
            return {'success': False, 'message': 'Category ID is required'}, 400
        if not price or price <= 0:
            return {'success': False, 'message': 'Valid price is required'}, 400
        if not original_price or original_price <= 0:
            return {'success': False, 'message': 'Valid original price is required'}, 400

        now = datetime.now(timezone.utc)

        db = get_db()
        try:
            product = Product(
                DealerId=g.current_user.UserId,
                CategoryId=category_id,
                Name=name,
                Description=data.get('description', '').strip() or None,
                Price=price,
                OriginalPrice=original_price,
                ImageUrl=data.get('imageUrl', '').strip() or None,
                Stock=stock,
                ApprovalStatus='Pending',
                AverageRating=0,
                DiscountPercent=0,
                CreatedAt=now,
                UpdatedAt=now
            )
            db.add(product)
            db.commit()
            db.refresh(product)

            return {
                'success': True,
                'message': 'Product submitted for review',
                'data': product.to_dict()
            }, 201
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()


@api.route('/products/<int:product_id>')
class DealerProductDetail(Resource):
    @api.doc(security='basicAuth')
    @role_required('Dealer')
    def get(self, product_id):
        """Get a single product owned by the current dealer"""
        db = get_db()
        try:
            product = db.query(Product).filter(
                Product.ProductId == product_id,
                Product.DealerId == g.current_user.UserId
            ).first()

            if not product:
                return {'success': False, 'message': 'Product not found'}, 404

            return {'success': True, 'data': product.to_dict()}, 200
        finally:
            db.close()

    @api.doc(security='basicAuth')
    @api.expect(product_model)
    @role_required('Dealer')
    def put(self, product_id):
        """Update a product (only own products, resets to Pending if was Rejected)"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        db = get_db()
        try:
            product = db.query(Product).filter(
                Product.ProductId == product_id,
                Product.DealerId == g.current_user.UserId
            ).first()

            if not product:
                return {'success': False, 'message': 'Product not found or not owned by you'}, 404

            now = datetime.now(timezone.utc)

            if 'name' in data:
                product.Name = data['name'].strip()
            if 'description' in data:
                product.Description = data['description'].strip() or None
            if 'categoryId' in data:
                product.CategoryId = data['categoryId']
            if 'price' in data:
                product.Price = data['price']
            if 'originalPrice' in data:
                product.OriginalPrice = data['originalPrice']
            if 'imageUrl' in data:
                product.ImageUrl = data['imageUrl'].strip() or None
            if 'stock' in data:
                product.Stock = data['stock']

            # Reset to pending on edit (if not already approved)
            if product.ApprovalStatus in ('Rejected', 'Pending'):
                product.ApprovalStatus = 'Pending'
                product.ReviewerNotes = None
                product.ReviewedBy = None
                product.ReviewedAt = None

            product.UpdatedAt = now
            db.commit()
            db.refresh(product)

            return {
                'success': True,
                'message': 'Product updated successfully',
                'data': product.to_dict()
            }, 200
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()
