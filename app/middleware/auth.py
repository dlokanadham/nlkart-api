import base64
import time
from functools import wraps
from flask import request, jsonify, g
from app.database import get_db
from app.models.user import User

# In-memory token store: { token_string: { 'username': ..., 'created_at': ... } }
active_tokens = {}


def decode_token(token):
    """Decode a base64 token and return the username."""
    try:
        decoded = base64.b64decode(token).decode('utf-8')
        parts = decoded.split(':')
        if len(parts) >= 2:
            return parts[0]
    except Exception:
        pass
    return None


def create_token(username):
    """Create a base64 token for the given username."""
    timestamp = str(int(time.time()))
    token_data = f"{username}:{timestamp}"
    token = base64.b64encode(token_data.encode('utf-8')).decode('utf-8')
    active_tokens[token] = {
        'username': username,
        'created_at': time.time()
    }
    return token


def remove_token(token):
    """Remove a token from the active tokens store."""
    active_tokens.pop(token, None)


def get_current_user():
    """Extract and validate the current user from the Authorization header."""
    auth_header = request.headers.get('Authorization', '')

    if not auth_header:
        return None, 'Authorization header is missing'

    # Support "Bearer <token>" format
    parts = auth_header.split(' ')
    if len(parts) == 2 and parts[0].lower() == 'bearer':
        token = parts[1]
    else:
        token = auth_header

    # Check if token is in active tokens
    token_info = active_tokens.get(token)
    if not token_info:
        # Try decoding it anyway (for flexibility)
        username = decode_token(token)
        if not username:
            return None, 'Invalid or expired token'
    else:
        username = token_info['username']

    # Look up user in database
    db = get_db()
    try:
        user = db.query(User).filter(User.Username == username, User.IsActive == True).first()
        if not user:
            return None, 'User not found or inactive'
        return user, None
    finally:
        db.close()


def auth_required(f):
    """Decorator that requires a valid auth token."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user, error = get_current_user()
        if error:
            return jsonify({'success': False, 'message': error}), 401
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
                return jsonify({'success': False, 'message': error}), 401

            # Load role info
            db = get_db()
            try:
                user = db.query(User).filter(User.UserId == user.UserId).first()
                if not user or not user.role:
                    return jsonify({'success': False, 'message': 'User role not found'}), 403
                if user.role.RoleName not in role_names:
                    return jsonify({
                        'success': False,
                        'message': f'Access denied. Required role(s): {", ".join(role_names)}'
                    }), 403
                g.current_user = user
                return f(*args, **kwargs)
            finally:
                db.close()
        return decorated
    return decorator
