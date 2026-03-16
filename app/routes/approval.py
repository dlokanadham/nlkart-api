from datetime import datetime, timezone
from flask import request, g
from flask_restx import Namespace, Resource, fields
from app.database import get_db
from app.models.product import Product
from app.models.notification import Notification
from app.middleware.auth import role_required

api = Namespace('reviewer', description='Product approval/rejection by reviewers')

review_action_model = api.model('ReviewAction', {
    'notes': fields.String(required=False, description='Reviewer notes')
})


@api.route('/pending')
class PendingProducts(Resource):
    @api.doc(security='basicAuth')
    @role_required('Reviewer')
    def get(self):
        """Get all products pending review"""
        db = get_db()
        try:
            products = db.query(Product).filter(
                Product.ApprovalStatus == 'Pending'
            ).order_by(Product.CreatedAt.asc()).all()

            return {
                'success': True,
                'data': [p.to_dict() for p in products]
            }, 200
        finally:
            db.close()


@api.route('/product/<int:product_id>')
class ReviewerProductDetail(Resource):
    @api.doc(security='basicAuth')
    @role_required('Reviewer')
    def get(self, product_id):
        """Get a single product for review (any status)"""
        db = get_db()
        try:
            product = db.query(Product).filter(
                Product.ProductId == product_id
            ).first()

            if not product:
                return {'success': False, 'message': 'Product not found'}, 404

            return {
                'success': True,
                'data': product.to_dict()
            }, 200
        finally:
            db.close()


@api.route('/approve/<int:product_id>')
class ApproveProduct(Resource):
    @api.doc(security='basicAuth')
    @api.expect(review_action_model)
    @role_required('Reviewer')
    def post(self, product_id):
        """Approve a pending product"""
        data = request.get_json() or {}
        notes = data.get('notes', '').strip()

        db = get_db()
        try:
            product = db.query(Product).filter(
                Product.ProductId == product_id,
                Product.ApprovalStatus == 'Pending'
            ).first()

            if not product:
                return {'success': False, 'message': 'Product not found or not in pending status'}, 404

            now = datetime.now(timezone.utc)
            product.ApprovalStatus = 'Approved'
            product.ReviewerNotes = notes if notes else None
            product.ReviewedBy = g.current_user.UserId
            product.ReviewedAt = now
            product.UpdatedAt = now

            # Notify dealer
            notification = Notification(
                UserId=product.DealerId,
                Title='Product Approved',
                Message=f'Your product "{product.Name}" has been approved by a reviewer.',
                IsRead=False,
                CreatedAt=now
            )
            db.add(notification)

            db.commit()
            db.refresh(product)

            return {
                'success': True,
                'message': 'Product approved',
                'data': product.to_dict()
            }, 200
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()


@api.route('/reject/<int:product_id>')
class RejectProduct(Resource):
    @api.doc(security='basicAuth')
    @api.expect(review_action_model)
    @role_required('Reviewer')
    def post(self, product_id):
        """Reject a pending product"""
        data = request.get_json() or {}
        notes = data.get('notes', '').strip()

        db = get_db()
        try:
            product = db.query(Product).filter(
                Product.ProductId == product_id,
                Product.ApprovalStatus == 'Pending'
            ).first()

            if not product:
                return {'success': False, 'message': 'Product not found or not in pending status'}, 404

            now = datetime.now(timezone.utc)
            product.ApprovalStatus = 'Rejected'
            product.ReviewerNotes = notes if notes else 'Rejected without specific reason'
            product.ReviewedBy = g.current_user.UserId
            product.ReviewedAt = now
            product.UpdatedAt = now

            # Notify dealer
            notification = Notification(
                UserId=product.DealerId,
                Title='Product Rejected',
                Message=f'Your product "{product.Name}" has been rejected. Reason: {product.ReviewerNotes}',
                IsRead=False,
                CreatedAt=now
            )
            db.add(notification)

            db.commit()
            db.refresh(product)

            return {
                'success': True,
                'message': 'Product rejected',
                'data': product.to_dict()
            }, 200
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()
