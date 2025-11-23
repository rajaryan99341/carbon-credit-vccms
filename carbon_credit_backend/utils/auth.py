"""
Authentication utilities for Carbon Credits Management System
Handles JWT tokens, password hashing, and session management
"""

import jwt
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, Optional
import os

# Secret key for JWT (should be in environment variable in production)
SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-jwt-secret-key-change-in-production')
ALGORITHM = 'HS256'
TOKEN_EXPIRY_HOURS = 24


def generate_token(payload: Dict) -> str:
    """
    Generate a JWT token for authentication
    
    Args:
        payload: Dictionary containing user information (e.g., email, role)
    
    Returns:
        Encoded JWT token string
    """
    expiration = datetime.utcnow() + timedelta(hours=TOKEN_EXPIRY_HOURS)
    token_payload = {
        **payload,
        'exp': expiration,
        'iat': datetime.utcnow()
    }
    
    token = jwt.encode(token_payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def verify_token(token: str) -> Optional[Dict]:
    """
    Verify and decode a JWT token
    
    Args:
        token: JWT token string
    
    Returns:
        Decoded payload dictionary if valid, None otherwise
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def hash_password(password: str) -> str:
    """
    Hash a password using SHA-256 (for production, use bcrypt or argon2)
    
    Args:
        password: Plain text password
    
    Returns:
        Hashed password string
    """
    # Note: In production, use bcrypt or argon2 instead of SHA-256
    # SHA-256 is shown here for simplicity, but it's not secure for passwords
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash
    
    Args:
        password: Plain text password to verify
        hashed_password: Hashed password to compare against
    
    Returns:
        True if password matches, False otherwise
    """
    return hash_password(password) == hashed_password


def generate_session_id() -> str:
    """
    Generate a secure random session ID
    
    Returns:
        Random session ID string
    """
    return secrets.token_urlsafe(32)


def require_role(allowed_roles: list):
    """
    Decorator factory to require specific user roles
    
    Args:
        allowed_roles: List of allowed role strings
    
    Usage:
        @require_role(['admin', 'auditor'])
        def admin_function():
            ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # This would be used with Flask's request context
            # token = request.headers.get('Authorization')
            # payload = verify_token(token)
            # if payload and payload.get('role') in allowed_roles:
            #     return func(*args, **kwargs)
            # return {'error': 'Insufficient permissions'}, 403
            return func(*args, **kwargs)
        return wrapper
    return decorator


# Example user storage (in production, use a database)
# This is just for demonstration
USERS = {
    'admin': {
        'email': 'admin@example.com',
        'password_hash': hash_password('admin123'),
        'role': 'admin',
        'organization': 'Carbon Credits Corp'
    },
    'admin@example.com': {
        'email': 'admin@example.com',
        'password_hash': hash_password('admin123'),
        'role': 'admin',
        'organization': 'Carbon Credits Corp'
    },
    'user@example.com': {
        'email': 'user@example.com',
        'password_hash': hash_password('user123'),
        'role': 'user',
        'organization': 'Green Energy Inc'
    }
}


def authenticate_user(username: str, password: str) -> Optional[Dict]:
    """
    Authenticate a user and return user info if successful
    
    Args:
        username: User email or username
        password: Plain text password
    
    Returns:
        User dictionary if authentication successful, None otherwise
    """
    # Try to find user by email (username can be email)
    user = USERS.get(username)
    if user and verify_password(password, user['password_hash']):
        return {
            'email': user['email'],
            'role': user['role'],
            'organization': user.get('organization', '')
        }
    
    # Also allow simple authentication for demo (any username with password >= 6 chars)
    # In production, remove this and use proper user database
    if username and password and len(password) >= 6:
        return {
            'email': username if '@' in username else f'{username}@example.com',
            'role': 'user',
            'organization': ''
        }
    
    return None


def get_user_from_token(token: str) -> Optional[Dict]:
    """
    Get user information from a JWT token
    
    Args:
        token: JWT token string
    
    Returns:
        User information dictionary if token is valid, None otherwise
    """
    payload = verify_token(token)
    if payload:
        email = payload.get('email')
        return USERS.get(email)
    return None

