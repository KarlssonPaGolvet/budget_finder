"""
Decorators for checking user authentication via tokens.
This module provides decorators to check if a request contains a valid token
in the Authorization header.
"""
from flask import request, jsonify
from functools import wraps
from database_utils import get_email_by_token

def check_required_token(func):
    """
    Decorator to check if the request contains a valid token in the Authorization header.
    If the token is valid, it retrieves the user's email and passes it to the wrapped function.
    If the token is missing or invalid, it returns an error response.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        """
        Retrieves the token from the request headers and validates it.
        If valid, retrieves the user's email and calls the wrapped function.
        """
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': "Missing token"}), 400
        email = get_email_by_token(token)
        if not email:
            return jsonify({'error': "Invalid token"}), 401
        return func(email, *args, **kwargs)
    return wrapper

def check_optional_token(func):
    """
    Decorator to check if the request contains a valid token in the Authorization header.
    If the token is valid, it retrieves the user's email and passes it to the wrapped function.
    If the token is missing or invalid, it calls the wrapped function with None as the email.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        """
        Retrieves the token from the request headers and validates it.
        If valid, retrieves the user's email and calls the wrapped function.
        If invalid or missing, calls the wrapped function with None as the email.
        """
        token = request.headers.get('Authorization')
        email = get_email_by_token(token) if token else None
        return func(email, *args, **kwargs)  # email is None if not logged in
    return wrapper
