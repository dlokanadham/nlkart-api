from datetime import datetime, timezone
from flask import request, g
from flask_restx import Namespace, Resource, fields
import bcrypt
from app.database import get_db
from app.models.user import User, Role
from app.middleware.auth import role_required

api = Namespace('admin', description='Admin user management')

user_model = api.model('CreateUser', {
    'email': fields.String(required=True, description='Email address'),
    'username': fields.String(required=True, description='Username'),
    'password': fields.String(required=True, description='Password'),
    'firstName': fields.String(required=True, description='First name'),
    'lastName': fields.String(required=True, description='Last name'),
    'roleId': fields.Integer(required=True, description='Role ID'),
    'walletBalance': fields.Float(required=False, default=0, description='Wallet balance')
})

update_user_model = api.model('UpdateUser', {
    'email': fields.String(required=False, description='Email address'),
    'firstName': fields.String(required=False, description='First name'),
    'lastName': fields.String(required=False, description='Last name'),
    'roleId': fields.Integer(required=False, description='Role ID'),
    'walletBalance': fields.Float(required=False, description='Wallet balance')
})


@api.route('/users')
class UserList(Resource):
    @api.doc(security='basicAuth')
    @role_required('Administrator')
    def get(self):
        """Get all users"""
        db = get_db()
        try:
            users = db.query(User).order_by(User.UserId).all()
            return {
                'success': True,
                'data': [u.to_dict() for u in users]
            }, 200
        finally:
            db.close()

    @api.doc(security='basicAuth')
    @api.expect(user_model)
    @role_required('Administrator')
    def post(self):
        """Create a new user"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        first_name = data.get('firstName', '').strip()
        last_name = data.get('lastName', '').strip()
        role_id = data.get('roleId')

        if not all([username, email, password, first_name, last_name, role_id]):
            return {'success': False, 'message': 'All fields are required'}, 400

        db = get_db()
        try:
            # Check for existing username or email
            existing = db.query(User).filter(
                (User.Username == username) | (User.Email == email)
            ).first()
            if existing:
                return {'success': False, 'message': 'Username or email already exists'}, 409

            # Hash password
            password_hash = bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt(rounds=12)
            ).decode('utf-8')

            now = datetime.now(timezone.utc)
            user = User(
                Email=email,
                Username=username,
                PasswordHash=password_hash,
                FirstName=first_name,
                LastName=last_name,
                RoleId=role_id,
                WalletBalance=data.get('walletBalance', 0),
                IsActive=True,
                CreatedAt=now,
                UpdatedAt=now
            )
            db.add(user)
            db.commit()
            db.refresh(user)

            return {
                'success': True,
                'message': 'User created successfully',
                'data': user.to_dict()
            }, 201
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()


@api.route('/users/<int:user_id>')
class UserDetail(Resource):
    @api.doc(security='basicAuth')
    @api.expect(update_user_model)
    @role_required('Administrator')
    def put(self, user_id):
        """Update user details"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        db = get_db()
        try:
            user = db.query(User).filter(User.UserId == user_id).first()
            if not user:
                return {'success': False, 'message': 'User not found'}, 404

            if 'email' in data:
                # Check email uniqueness
                existing = db.query(User).filter(
                    User.Email == data['email'],
                    User.UserId != user_id
                ).first()
                if existing:
                    return {'success': False, 'message': 'Email already in use'}, 409
                user.Email = data['email'].strip()

            if 'firstName' in data:
                user.FirstName = data['firstName'].strip()
            if 'lastName' in data:
                user.LastName = data['lastName'].strip()
            if 'roleId' in data:
                user.RoleId = data['roleId']
            if 'walletBalance' in data:
                user.WalletBalance = data['walletBalance']
            if 'password' in data and data['password']:
                password_hash = bcrypt.hashpw(
                    data['password'].encode('utf-8'),
                    bcrypt.gensalt(rounds=12)
                ).decode('utf-8')
                user.PasswordHash = password_hash

            user.UpdatedAt = datetime.now(timezone.utc)
            db.commit()
            db.refresh(user)

            return {
                'success': True,
                'message': 'User updated successfully',
                'data': user.to_dict()
            }, 200
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()


@api.route('/users/<int:user_id>/toggle')
class UserToggle(Resource):
    @api.doc(security='basicAuth')
    @role_required('Administrator')
    def put(self, user_id):
        """Toggle user active/inactive status"""
        db = get_db()
        try:
            user = db.query(User).filter(User.UserId == user_id).first()
            if not user:
                return {'success': False, 'message': 'User not found'}, 404

            # Don't allow deactivating yourself
            if user.UserId == g.current_user.UserId:
                return {'success': False, 'message': 'Cannot deactivate your own account'}, 400

            user.IsActive = not user.IsActive
            user.UpdatedAt = datetime.now(timezone.utc)
            db.commit()
            db.refresh(user)

            status = 'activated' if user.IsActive else 'deactivated'
            return {
                'success': True,
                'message': f'User {status} successfully',
                'data': user.to_dict()
            }, 200
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()


@api.route('/roles')
class RoleList(Resource):
    @api.doc(security='basicAuth')
    @role_required('Administrator')
    def get(self):
        """Get all roles"""
        db = get_db()
        try:
            roles = db.query(Role).order_by(Role.RoleId).all()
            return {
                'success': True,
                'data': [r.to_dict() for r in roles]
            }, 200
        finally:
            db.close()
