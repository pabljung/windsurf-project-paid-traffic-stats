from functools import wraps
from flask import request, jsonify
import os
import logging

logger = logging.getLogger(__name__)

def require_auth(f):
    """Decorator for API endpoints that require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # For now, we'll implement a simple API key authentication
        # In production, you might want to use JWT tokens or OAuth
        
        api_key = request.headers.get('X-API-Key')
        expected_key = os.getenv('API_KEY')
        
        # If no API key is configured, allow all requests (development mode)
        if not expected_key:
            return f(*args, **kwargs)
        
        if not api_key or api_key != expected_key:
            return jsonify({'error': 'Invalid or missing API key'}), 401
        
        return f(*args, **kwargs)
    
    return decorated_function
