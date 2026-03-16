from flask import request, jsonify
from flask_restx import Namespace, Resource, fields
import bcrypt
from app.database import get_db
from app.models.user import User
from app.middleware.auth import create_token, auth_required, get_current_user

api = Namespace('auth', description='Authentication operations')

login_model = api.model('Login', {
    'username': fields.String(required=True, description='Username'),
    'password': fields.String(required=True, description='Password')
})


@api.route('/login')
class Login(Resource):
    @api.expect(login_model)
    def post(self):
        """Login with username and password, returns auth token"""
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

            # Create token
            token = create_token(username)

            return {
                'success': True,
                'message': 'Login successful',
                'data': {
                    'token': token,
                    'user': user.to_dict()
                }
            }, 200
        finally:
            db.close()


@api.route('/me')
class Me(Resource):
    @api.doc(security='Bearer')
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
