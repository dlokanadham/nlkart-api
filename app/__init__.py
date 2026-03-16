from flask import Flask, jsonify
from flask_cors import CORS
from flask_restx import Api
from app.config import SECRET_KEY, CORS_ORIGINS


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = SECRET_KEY
    app.config['RESTX_MASK_SWAGGER'] = False

    # CORS
    CORS(app, resources={r"/api/*": {"origins": CORS_ORIGINS}}, supports_credentials=True)

    # Flask-RESTX API with Swagger
    authorizations = {
        'basicAuth': {
            'type': 'basic',
            'description': 'Use your username and password (e.g. admin / Testing@123)'
        }
    }

    api = Api(
        app,
        version='1.0',
        title='NLKart API',
        description='E-commerce API for NLKart - Browse, buy, and manage products',
        doc='/swagger',
        authorizations=authorizations,
        security='basicAuth'
    )

    # Register namespaces (route groups)
    from app.routes.auth import api as auth_ns
    from app.routes.products import api as products_ns
    from app.routes.cart import api as cart_ns
    from app.routes.orders import api as orders_ns
    from app.routes.reviews import api as reviews_ns
    from app.routes.dealer import api as dealer_ns
    from app.routes.approval import api as approval_ns
    from app.routes.users import api as users_ns
    from app.routes.admin_utils import api as admin_utils_ns
    from app.routes.notifications import api as notifications_ns
    from app.routes.wallet import api as wallet_ns

    api.add_namespace(auth_ns, path='/api/auth')
    api.add_namespace(products_ns, path='/api/products')
    api.add_namespace(cart_ns, path='/api/cart')
    api.add_namespace(orders_ns, path='/api/orders')
    api.add_namespace(reviews_ns, path='/api/reviews')
    api.add_namespace(dealer_ns, path='/api/dealer')
    api.add_namespace(approval_ns, path='/api/reviewer')
    api.add_namespace(users_ns, path='/api/admin')
    api.add_namespace(admin_utils_ns, path='/api/admin/utils')
    api.add_namespace(notifications_ns, path='/api/notifications')
    api.add_namespace(wallet_ns, path='/api/wallet')

    # Health check
    @app.route('/api/health')
    def health():
        return jsonify({'status': 'ok', 'service': 'nlkart-api'})

    # Global error handlers
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'success': False, 'message': 'Resource not found'}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

    return app
