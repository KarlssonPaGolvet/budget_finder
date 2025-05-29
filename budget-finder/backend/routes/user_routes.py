"""
User routes for managing user data, including retrieving user information,
updating usernames and passwords.
This module provides endpoints for authenticated users to manage their account details.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    get_user_info,
    get_user_by_username,
    update_username,
    update_password,
    get_user_password
)
from decorators import check_required_token
import bcrypt

user_bp = Blueprint('user', __name__) # User Blueprint

@user_bp.route('/api/get_user_data', methods=['GET'])
@check_required_token
def get_user_data_route(email):
    """
    Retrieves user data for the authenticated user.
    Requires:
        'Authorization' header with a valid token.
    Returns:
        200 OK: If the user data was successfully retrieved.
        400 Bad Request: If token is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the user does not exist.
    """
    user = get_user_info(email)
    if not user:
        return jsonify({'error': "User not found"}), 404

    return jsonify({'message': "Successfully retrieved user data", 'email': user[0], 'username': user[1]}), 200

@user_bp.route('/api/update_username', methods=['PUT'])
@check_required_token
def update_username_route(email):
    """
    Updates the username of the authenticated user.
    Requires:
        'Authorization' header with a valid token.
        JSON body with 'username' (the new username).
    Returns:
        200 OK: If the username was successfully updated.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the user does not exist.
    """
    new_username = request.get_json().get('username')
    if not new_username:
        return jsonify({'error': "New username is required"}), 400

    if get_user_by_username(new_username):
        return jsonify({'error': "Username already taken"}), 400

    update_username(email, new_username)
    return jsonify({'message': "Username updated successfully"}), 200

@user_bp.route('/api/update_password', methods=['PUT'])
@check_required_token
def update_password_route(email):
    """
    Updates the password of the authenticated user.
    Requires:
        'Authorization' header with a valid token.
        JSON body with 'new_password' and 'old_password'.
    Returns:
        200 OK: If the password was successfully updated.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the user does not exist.
    """
    data = request.get_json()
    new_password = data.get('new_password')
    old_password = data.get('old_password')
    if not new_password:
        return jsonify({'error': "New password is required"}), 400

    if not old_password:
        return jsonify({'error': "Old password is required"}), 400

    if new_password == old_password:
        return jsonify({'error': "New password cannot be the same as old password"}), 400

    current_password_hash = get_user_password(email)
    if not current_password_hash:
        return jsonify({'error': "User not found"}), 404

    if not bcrypt.checkpw(old_password.encode('utf-8'), current_password_hash.encode('utf-8')):
        return jsonify({'error': "Old password is incorrect"}), 400

    update_password(email, new_password)
    return jsonify({'message': "Password updated successfully"}), 200
