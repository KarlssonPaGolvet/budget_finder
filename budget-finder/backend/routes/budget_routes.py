"""
Budget Management Routes for creating, retrieving, updating, and deleting budgets.
This module provides endpoints for managing user budgets, including creating new budgets,
retrieving existing budgets, updating their visibility status, and deleting budgets along 
with their elements.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    get_user_budgets,
    create_budget,
    delete_budget_and_elements,
    update_budget_status,
    budget_exists,
    get_budget_status,
    get_budget_last_updated,
    update_budget_last_updated
)
from decorators import check_required_token, check_optional_token
from socket_handler import socketio

budget_bp = Blueprint('budget', __name__)

@budget_bp.route('/api/create_budget', methods=['POST'])
@check_required_token
def create_new_budget_route(email):
    """
    Creates a new budget for the authenticated user.
    Requires:
        'Authorization' header with a valid token.
        JSON body with 'budget_name' (the name of the new budget).
    Returns:
        201 Created: If the budget was created successfully.
        400 Bad Request: If token or budget name is missing.
        401 Unauthorized: If the token is invalid.
        409 Conflict: If the budget name already exists.
    """
    name = request.get_json().get('budget_name')
    if not name:
        return jsonify({'error': "Missing budget name"}), 400
    
    create_budget(email, name)
    return jsonify({'message': "Budget created successfully"}), 201
    
@budget_bp.route('/api/get_budgets', methods=['GET'])
@check_required_token
def get_budgets_route(email):
    """
    Retrieves all budgets associated with the authenticated user.
    Requires:
        'Authorization' header with a valid token.
    Returns:
        200 OK: If the budgets were retrieved successfully.
        400 Bad Request: If token is missing.
        401 Unauthorized: If the token is invalid.
    """
    budgets = get_user_budgets(email)
    return jsonify({'message': "Budgets retrieved successfully", 'budgets': budgets}), 200

@budget_bp.route('/api/delete_budget', methods=['DELETE'])
@check_required_token
def delete_budget_route(email):
    """
    Deletes a specified budget and all its elements.
    Requires:
        'Authorization' header with a valid token.
        JSON body with 'budget_name'.
    Returns:
        200 OK: If the budget was deleted successfully.
        400 Bad Request: If token or budget name is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget does not exist.
    """
    budget_name = request.get_json().get('budget_name')
    if not budget_name:
        return jsonify({'error': "Missing budget name"}), 400

    delete_budget_and_elements(email, budget_name)
    return jsonify({'message': "Budget deleted successfully"}), 200

@budget_bp.route('/api/update_budget_status', methods=['PUT'])
@check_required_token
def update_budget_status_route(email):
    """
    Updates the visibility status (public/private) of a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'status': New status ('public' or 'private').
    Returns:
        200 OK: If the budget status was updated successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    new_status = data.get('status')
    if not budget_name or new_status not in ['public', 'private']:
        return jsonify({'error': "Missing budget name or invalid status"}), 400

    if not budget_exists(email, budget_name):
        return jsonify({'error': "Budget not found"}), 404

    update_budget_status(email, budget_name, new_status)
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': f"Status updated to {new_status} successfully"}), 200

@budget_bp.route('/api/get_budget_status', methods=['POST'])
@check_required_token
def get_budget_status_route(email):
    """
    Retrieves the visibility status (public/private) of a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
    Returns:
        200 OK: The current visibility status of the budget.
        400 Bad Request: If token or budget name is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget does not exist.
    """
    budget_name = request.get_json().get('budget_name')
    if not budget_name:
        return jsonify({'error': "Missing budget name"}), 400

    status = get_budget_status(email, budget_name)
    if status is None:
        return jsonify({'error': "Budget not found"}), 404

    return jsonify({'status': status}), 200

@budget_bp.route('/api/update_last_changed', methods=['PUT'])
@check_required_token
def update_last_updated_route(email):
    """
    Updates the last modified timestamp for a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
    Returns:
        200 OK: If the last modified timestamp was updated successfully.
        400 Bad Request: If token or budget name is missing.
        401 Unauthorized: If the token is invalid.
        403 Forbidden: If the user does not own the budget.
    """
    budget_name = request.get_json().get('budget_name')
    if not budget_name:
        return jsonify({'error': "Missing budget name"}), 400

    if not update_budget_last_updated(email, budget_name):
        return jsonify({'error': "You do not own this budget"}), 403

    return jsonify({'message': "Last modified timestamp updated successfully"}), 200

@budget_bp.route('/api/get_last_updated', methods=['GET'])
@check_optional_token
def get_last_updated_route(requester_email):
    """
    Retrieves the last updated timestamp for a specific budget.
    Requires:
        'Authorization' header with optional token.
        Query parameters:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: If the budget exists and is public, returns the last updated timestamp.
        400 Bad Request: If required parameters are missing.
        403 Forbidden: If the budget is private and the user is not the owner.
        404 Not Found: If the budget does not exist.
    """
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    success, message, timestamp = get_budget_last_updated(
        requester_email, owner_email, budget_name
    )
    if not success:
        status_code = 404 if message == "Budget not found" else 403
        return jsonify({'error': message}), status_code

    return jsonify({'message': message, 'last_updated': timestamp}), 200
