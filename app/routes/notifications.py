from flask import g
from flask_restx import Namespace, Resource
from app.database import get_db
from app.models.notification import Notification
from app.middleware.auth import auth_required

api = Namespace('notifications', description='User notifications')


@api.route('')
class NotificationList(Resource):
    @api.doc(security='basicAuth')
    @auth_required
    def get(self):
        """Get all notifications for the current user"""
        db = get_db()
        try:
            notifications = db.query(Notification).filter(
                Notification.UserId == g.current_user.UserId
            ).order_by(Notification.CreatedAt.desc()).all()

            unread_count = sum(1 for n in notifications if not n.IsRead)

            return {
                'success': True,
                'data': {
                    'notifications': [n.to_dict() for n in notifications],
                    'unreadCount': unread_count,
                    'totalCount': len(notifications)
                }
            }, 200
        finally:
            db.close()


@api.route('/<int:notification_id>/read')
class NotificationRead(Resource):
    @api.doc(security='basicAuth')
    @auth_required
    def put(self, notification_id):
        """Mark a notification as read"""
        db = get_db()
        try:
            notification = db.query(Notification).filter(
                Notification.NotificationId == notification_id,
                Notification.UserId == g.current_user.UserId
            ).first()

            if not notification:
                return {'success': False, 'message': 'Notification not found'}, 404

            notification.IsRead = True
            db.commit()

            return {
                'success': True,
                'message': 'Notification marked as read'
            }, 200
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()
