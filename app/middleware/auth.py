import base64
from functools import wraps
from flask import request, g
import bcrypt
from app.database import get_db
from app.models.user import User


def get_current_user():
    """Extract and validate the current user from the Authorization header.

    Supports Basic Auth: Authorization: Basic base64(username:password)
    """
    auth_header = request.headers.get('Authorization', '')

    if not auth_header:
        return None, 'Authorization header is missing'

    # Parse Basic Auth header
    parts = auth_header.split(' ')
    if len(parts) != 2 or parts[0].lower() != 'basic':
        return None, 'Invalid authorization format. Use Basic Auth.'

    try:
        decoded = base64.b64decode(parts[1]).decode('utf-8')
        username, password = decoded.split(':', 1)
    except Exception:
        return None, 'Invalid authorization credentials'

    if not username or not password:
        return None, 'Username and password are required'

    # Look up user in database and verify password
    db = get_db()
    try:
        user = db.query(User).filter(User.Username == username, User.IsActive == True).first()
        if not user:
            return None, 'Invalid username or password'

        # Verify password with bcrypt
        try:
            password_valid = bcrypt.checkpw(
                password.encode('utf-8'),
                user.PasswordHash.encode('utf-8')
            )
        except Exception:
            return None, 'Invalid username or password'

        if not password_valid:
            return None, 'Invalid username or password'

        return user, None
    finally:
        db.close()


def auth_required(f):
    """Decorator that requires valid Basic Auth credentials."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user, error = get_current_user()
        if error:
            return {'success': False, 'message': error}, 401
        g.current_user = user
        return f(*args, **kwargs)
    return decorated


def role_required(*role_names):
    """Decorator that requires the user to have one of the specified roles."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user, error = get_current_user()
            if error:
                return {'success': False, 'message': error}, 401

            # Load role info
            db = get_db()
            try:
                user = db.query(User).filter(User.UserId == user.UserId).first()
                if not user or not user.role:
                    return {'success': False, 'message': 'User role not found'}, 403
                if user.role.RoleName not in role_names:
                    return {
                        'success': False,
                        'message': f'Access denied. Required role(s): {", ".join(role_names)}'
                    }, 403
                g.current_user = user
                return f(*args, **kwargs)
            finally:
                db.close()
        return decorated
    return decorator
