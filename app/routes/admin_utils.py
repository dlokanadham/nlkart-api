from flask_restx import Namespace, Resource
from app.middleware.auth import role_required

api = Namespace('admin/utils', description='Admin utility operations')


@api.route('/run-rating')
class RunRating(Resource):
    @api.doc(security='basicAuth')
    @role_required('Administrator')
    def post(self):
        """Run the rating recalculation utility (mock)"""
        return {
            'success': True,
            'message': 'Rating recalculation completed',
            'data': {
                'utility': 'run-rating',
                'productsUpdated': 13,
                'status': 'completed',
                'note': 'Mock response - will connect to nlkart-utils later'
            }
        }, 200


@api.route('/run-offers')
class RunOffers(Resource):
    @api.doc(security='basicAuth')
    @role_required('Administrator')
    def post(self):
        """Run the offer/discount application utility (mock)"""
        return {
            'success': True,
            'message': 'Offer rules applied successfully',
            'data': {
                'utility': 'run-offers',
                'offersProcessed': 5,
                'productsUpdated': 8,
                'status': 'completed',
                'note': 'Mock response - will connect to nlkart-utils later'
            }
        }, 200


@api.route('/run-notifications')
class RunNotifications(Resource):
    @api.doc(security='basicAuth')
    @role_required('Administrator')
    def post(self):
        """Run the notification generation utility (mock)"""
        return {
            'success': True,
            'message': 'Notifications generated successfully',
            'data': {
                'utility': 'run-notifications',
                'notificationsCreated': 12,
                'status': 'completed',
                'note': 'Mock response - will connect to nlkart-utils later'
            }
        }, 200


@api.route('/run-all')
class RunAll(Resource):
    @api.doc(security='basicAuth')
    @role_required('Administrator')
    def post(self):
        """Run all utilities: ratings, offers, and notifications (mock)"""
        return {
            'success': True,
            'message': 'All utilities executed successfully',
            'data': {
                'utility': 'run-all',
                'results': [
                    {
                        'utility': 'run-rating',
                        'productsUpdated': 13,
                        'status': 'completed'
                    },
                    {
                        'utility': 'run-offers',
                        'offersProcessed': 5,
                        'productsUpdated': 8,
                        'status': 'completed'
                    },
                    {
                        'utility': 'run-notifications',
                        'notificationsCreated': 12,
                        'status': 'completed'
                    }
                ],
                'note': 'Mock response - will connect to nlkart-utils later'
            }
        }, 200
