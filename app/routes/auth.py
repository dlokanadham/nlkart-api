import base64
from flask import request, jsonify
from flask_restx import Namespace, Resource, fields
import bcrypt
from app.database import get_db
from app.models.user import User
from app.middleware.auth import auth_required, get_current_user

api = Namespace('auth', description='Authentication operations')

login_model = api.model('Login', {
    'username': fields.String(required=True, description='Username'),
    'password': fields.String(required=True, description='Password')
})


@api.route('/login')
class Login(Resource):
    @api.expect(login_model)
    def post(self):
        """Login with username and password, returns Basic Auth token"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        username = data.get('username', '').strip()
        password = data.get('password', '')

        if not username or not password:
            return {'success': False, 'message': 'Username and password are required'}, 400

        db = get_db()
        try:
            user = db.query(User).filter(User.Username == username).first()
            if not user:
                return {'success': False, 'message': 'Invalid username or password'}, 401

            if not user.IsActive:
                return {'success': False, 'message': 'Account is deactivated'}, 401

            # Verify password with bcrypt
            try:
                password_valid = bcrypt.checkpw(
                    password.encode('utf-8'),
                    user.PasswordHash.encode('utf-8')
                )
            except Exception:
                return {'success': False, 'message': 'Invalid username or password'}, 401

            if not password_valid:
                return {'success': False, 'message': 'Invalid username or password'}, 401

            # Return Basic Auth token (base64 of username:password)
            basic_token = base64.b64encode(f"{username}:{password}".encode('utf-8')).decode('utf-8')

            return {
                'success': True,
                'message': 'Login successful',
                'data': {
                    'token': basic_token,
                    'user': user.to_dict()
                }
            }, 200
        finally:
            db.close()


@api.route('/me')
class Me(Resource):
    @api.doc(security='basicAuth')
    def get(self):
        """Get current authenticated user info"""
        user, error = get_current_user()
        if error:
            return {'success': False, 'message': error}, 401

        db = get_db()
        try:
            # Re-fetch to get fresh data with role
            user = db.query(User).filter(User.UserId == user.UserId).first()
            if not user:
                return {'success': False, 'message': 'User not found'}, 404
            return {
                'success': True,
                'data': user.to_dict()
            }, 200
        finally:
            db.close()
