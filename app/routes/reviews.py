from datetime import datetime, timezone
from flask import request, g
from flask_restx import Namespace, Resource, fields
from sqlalchemy import func
from app.database import get_db
from app.models.review import ProductReview
from app.models.product import Product
from app.middleware.auth import auth_required, role_required

api = Namespace('reviews', description='Product review operations')

review_model = api.model('CreateReview', {
    'rating': fields.Integer(required=True, description='Rating 1-5'),
    'comment': fields.String(required=False, description='Review comment')
})


@api.route('/<int:product_id>')
class ReviewList(Resource):
    def get(self, product_id):
        """Get all reviews for a product"""
        db = get_db()
        try:
            product = db.query(Product).filter(Product.ProductId == product_id).first()
            if not product:
                return {'success': False, 'message': 'Product not found'}, 404

            reviews = db.query(ProductReview).filter(
                ProductReview.ProductId == product_id
            ).order_by(ProductReview.CreatedAt.desc()).all()

            return {
                'success': True,
                'data': {
                    'reviews': [r.to_dict() for r in reviews],
                    'averageRating': float(product.AverageRating) if product.AverageRating else 0,
                    'totalReviews': len(reviews)
                }
            }, 200
        finally:
            db.close()

    @api.doc(security='basicAuth')
    @api.expect(review_model)
    @role_required('EndUser')
    def post(self, product_id):
        """Add a review for a product"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        rating = data.get('rating')
        comment = data.get('comment', '').strip()

        if not rating or rating < 1 or rating > 5:
            return {'success': False, 'message': 'Rating must be between 1 and 5'}, 400

        db = get_db()
        try:
            # Check product exists and is approved
            product = db.query(Product).filter(
                Product.ProductId == product_id,
                Product.ApprovalStatus == 'Approved'
            ).first()

            if not product:
                return {'success': False, 'message': 'Product not found or not approved'}, 404

            # Check if user already reviewed this product
            existing = db.query(ProductReview).filter(
                ProductReview.ProductId == product_id,
                ProductReview.UserId == g.current_user.UserId
            ).first()

            if existing:
                return {'success': False, 'message': 'You have already reviewed this product'}, 409

            # Create review
            review = ProductReview(
                ProductId=product_id,
                UserId=g.current_user.UserId,
                Rating=rating,
                Comment=comment if comment else None,
                CreatedAt=datetime.now(timezone.utc)
            )
            db.add(review)
            db.flush()

            # Update product average rating
            avg_rating = db.query(func.avg(ProductReview.Rating)).filter(
                ProductReview.ProductId == product_id
            ).scalar()

            if avg_rating is not None:
                product.AverageRating = round(float(avg_rating), 2)

            db.commit()
            db.refresh(review)

            return {
                'success': True,
                'message': 'Review added successfully',
                'data': review.to_dict()
            }, 201
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()
