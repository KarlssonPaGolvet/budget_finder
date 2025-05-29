"""
Authorization routes for user sign-up, sign-in, and sign-out functionalities.
This module provides endpoints for user registration, authentication, and session management.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    get_user_by_email,
    get_user_by_username,
    sign_up_user,
    validate_login,
    get_token,
    sign_out_user,
    generate_token,
    sign_in_user
)

authorization_bp = Blueprint('auth', __name__) # Authorization Blueprint

@authorization_bp.route('/api/sign_up', methods=['POST'])
def sign_up_route():
    """
    Handles user sign-up by validating the provided email, username, and password.
    Expects:
        JSON body with 'email', 'username', and 'password'.
    Returns:
        201 Created: If the user was successfully created.
        400 Bad Request: If any required field is missing.
        409 Conflict: If the email or username already exists.
    """
    data = request.get_json()
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')
    if not email or not username or not password:
        return jsonify({'error': "Missing email, username or password"}), 400

    if get_user_by_email(email):
        return jsonify({'error': "Email already exists"}), 409
    if get_user_by_username(username):
        return jsonify({'error': "Username already taken"}), 409

    sign_up_user(email, username, password)
    return jsonify({'message': "Successfully created a new user"}), 201

@authorization_bp.route('/api/sign_in', methods=['POST'])
def sign_in_route():
    """
    Handles user sign-in by validating the provided credentials and returning a token.
    Expects:
        JSON body with 'email' and 'password'.
    Returns:
        200 OK: If the user was successfully logged in and a token is returned.
        400 Bad Request: If any required field is missing.
        401 Unauthorized: If the credentials are invalid.
    """
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return jsonify({'error': "Missing email or password"}), 400

    if not validate_login(email, password):
        return jsonify({'error': "Wrong email or password"}), 401

    old_token = get_token(email)
    if old_token:
        sign_out_user(old_token)
    token = generate_token()
    sign_in_user(email, token)
    return jsonify({'data': token, 'message': "Successfully signed in"}), 200

@authorization_bp.route('/api/sign_out', methods=['DELETE'])
def sign_out_route():
    """
    Logs out a user by deleting their token.
    Expects:
        'Authorization' header with the token.
    Returns:
        200 OK: If the user was successfully logged out.
        400 Bad Request: If the token is missing.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'error': "Missing token"}), 401

    email = sign_out_user(token)
    if not email:
        return jsonify({'error': "User not found"}), 404

    return jsonify({'message': f"User with email {email} has been deleted successfully"}), 200
