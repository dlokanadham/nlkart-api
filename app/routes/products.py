from flask import request
from flask_restx import Namespace, Resource
from sqlalchemy import or_
from app.database import get_db
from app.models.product import Product, Category

api = Namespace('products', description='Product browsing (public)')


@api.route('')
class ProductList(Resource):
    def get(self):
        """Get all approved products with optional search, category filter, and pagination"""
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 12, type=int)
        search = request.args.get('search', '', type=str).strip()
        category_id = request.args.get('category_id', None, type=int)
        sort_by = request.args.get('sort_by', 'name', type=str)
        sort_order = request.args.get('sort_order', 'asc', type=str)

        # Cap per_page
        per_page = min(per_page, 50)

        db = get_db()
        try:
            query = db.query(Product).filter(Product.ApprovalStatus == 'Approved')

            # Search filter
            if search:
                query = query.filter(
                    or_(
                        Product.Name.ilike(f'%{search}%'),
                        Product.Description.ilike(f'%{search}%')
                    )
                )

            # Category filter
            if category_id:
                query = query.filter(Product.CategoryId == category_id)

            # Sorting
            sort_column = getattr(Product, {
                'name': 'Name',
                'price': 'Price',
                'rating': 'AverageRating',
                'created': 'CreatedAt'
            }.get(sort_by, 'Name'), Product.Name)

            if sort_order.lower() == 'desc':
                query = query.order_by(sort_column.desc())
            else:
                query = query.order_by(sort_column.asc())

            # Total count
            total = query.count()

            # Pagination
            products = query.offset((page - 1) * per_page).limit(per_page).all()

            return {
                'success': True,
                'data': {
                    'products': [p.to_dict() for p in products],
                    'pagination': {
                        'page': page,
                        'perPage': per_page,
                        'total': total,
                        'totalPages': (total + per_page - 1) // per_page
                    }
                }
            }, 200
        finally:
            db.close()


@api.route('/<int:product_id>')
class ProductDetail(Resource):
    def get(self, product_id):
        """Get a single product by ID"""
        db = get_db()
        try:
            product = db.query(Product).filter(Product.ProductId == product_id).first()
            if not product:
                return {'success': False, 'message': 'Product not found'}, 404

            return {
                'success': True,
                'data': product.to_dict()
            }, 200
        finally:
            db.close()


@api.route('/search')
class ProductSearch(Resource):
    def get(self):
        """Search approved products by keyword"""
        q = request.args.get('q', '', type=str).strip()
        if not q:
            return {'success': False, 'message': 'Search query (q) is required'}, 400

        db = get_db()
        try:
            products = db.query(Product).filter(
                Product.ApprovalStatus == 'Approved',
                or_(
                    Product.Name.ilike(f'%{q}%'),
                    Product.Description.ilike(f'%{q}%')
                )
            ).order_by(Product.Name).limit(20).all()

            return {
                'success': True,
                'data': [p.to_dict() for p in products]
            }, 200
        finally:
            db.close()


@api.route('/categories')
class CategoryList(Resource):
    def get(self):
        """Get all active categories"""
        db = get_db()
        try:
            categories = db.query(Category).filter(Category.IsActive == True).order_by(Category.Name).all()
            return {
                'success': True,
                'data': [c.to_dict() for c in categories]
            }, 200
        finally:
            db.close()
