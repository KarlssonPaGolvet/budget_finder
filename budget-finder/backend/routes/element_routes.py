"""
Edits and manages budget elements in a user's budget.
This module provides routes for creating, retrieving, updating, and deleting budget elements,
as well as managing their visibility status.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    create_budget_element,
    get_budget_elements_by_path,
    delete_budget_element,
    update_budget_element_amount,
    get_budget_element_amount,
    budget_exists,
    get_budget_element_status,
    get_budget_status,
    get_budget_element_parent_and_status,
    update_budget_element_status,
    set_all_children_private
)
from decorators import check_required_token, check_optional_token
from socket_handler import socketio

element_bp = Blueprint('element', __name__) # Element Blueprint

@element_bp.route('/api/create_budget_element', methods=['POST'])
@check_required_token
def create_budget_element_route(email):
    """
    Creates a new budget element under a specified parent path in a given budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'element_name': Name of the new budget element.
            - 'amount': Amount associated with the new element.
            - 'path': Path of the parent element.
            - 'parent_path': Path of the parent element.
    Returns:
        201 Created: If the budget element was created successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    element_name = data.get('element_name')
    amount = data.get('amount')
    path = data.get('path')
    parent_path = data.get('parent_path')
    if not budget_name or not element_name or amount is None or not path:
        return jsonify({'error': "Missing required fields"}), 400

    if not budget_exists(email, budget_name):
        return jsonify({'error': "Budget not found"}), 404

    create_budget_element(email, budget_name, element_name, amount, path, parent_path)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': "Budget element created successfully"}), 201

@element_bp.route('/api/get_budget_elements_by_parent', methods=['POST'])
@check_optional_token
def get_elements_by_parent_route(requester_email):
    """
    Retrieves all budget elements under a specified parent path in a given budget.
    Requires:
        'Authorization' header with optional token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'parent_path': Path of the parent element.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: If the elements were retrieved successfully.
        400 Bad Request: If required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    parent_path = data.get('parent_path')
    owner_email = data.get('owner_email')
    if not budget_name or parent_path is None or not owner_email:
        return jsonify({'error': "Missing budget name, parent path, or owner email"}), 400

    elements = get_budget_elements_by_path(requester_email, owner_email, budget_name, parent_path)
    return jsonify({'message': "Budget elements retrieved successfully", 'elements': [
        {'name': name, 'amount': amount, 'path': path, 'parent_path': parent, 'status': status}
        for name, amount, path, parent, status in elements
    ]}), 200

@element_bp.route('/api/delete_budget_element', methods=['DELETE'])
@check_required_token
def delete_budget_element_route(email):
    """
    Deletes a specified budget element and all its children
    from a given budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element to delete.
    Returns:
        200 OK: If the element was deleted successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget or element does not exist.
    """
    data = request.get_json()
    path = data.get('path')
    budget_name = data.get('budget_name')
    if not path or not budget_name:
        return jsonify({'error': "Missing element path or budget name"}), 400

    delete_budget_element(email, budget_name, path)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': f"Budget element '{path}' and all its children deleted successfully"}), 200

@element_bp.route('/api/update_budget_element_amount', methods=['PUT'])
@check_required_token
def update_budget_element_amount_route(email):
    """
    Updates the amount assigned to a specific budget element.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'new_amount': New amount to assign to the element.
    Returns:
        200 OK: If the amount was updated successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget or element does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    path = data.get('path')
    new_amount = data.get('new_amount')
    if not budget_name or not path or new_amount is None:
        return jsonify({'error': "Missing budget name, element path or new amount"}), 400

    update_budget_element_amount(email, budget_name, path, new_amount)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': f"Amount for budget element '{path}' updated successfully"}), 200

@element_bp.route('/api/get_budget_element_amount', methods=['POST'])
@check_optional_token
def get_budget_element_amount_route(requester_email):
    """
    Retrieves the amount assigned to a specific budget element.
    Requires:
        'Authorization' header with optional token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: If the amount was retrieved successfully.
        400 Bad Request: If required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget or element does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    path = data.get('path')
    owner_email = data.get('owner_email')
    if not budget_name or not path or not owner_email:
        return jsonify({'error': "Missing required fields"}), 400

    amount = get_budget_element_amount(requester_email, owner_email, budget_name, path)
    if amount is None:
        return jsonify({'error': "Budget element not found or access denied"}), 404

    return jsonify({'message': "Budget element amount retrieved successfully", 'amount': amount}), 200

@element_bp.route('/api/get_budget_element_status', methods=['POST'])
@check_required_token
def get_budget_element_status_route(email):
    """
    Retrieves the visibility status (public/private) of a specific budget element.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
    Returns:
        200 OK: The current visibility status of the budget element.
        400 Bad Request: If token, budget name, or path is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget or element does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    path = data.get('path')
    if not budget_name or not path:
        return jsonify({'error': "Missing budget name or element path"}), 400

    status = get_budget_element_status(email, budget_name, path)
    if status is None:
        return jsonify({'error': "Budget element not found"}), 404

    return jsonify({'message': "Successfully retrieved budget element status", 'status': status}), 200

@element_bp.route('/api/get_budget_element_status_from_email', methods=['POST'])
def get_budget_element_status_from_email_route():
    """
    Retrieves the visibility status (public/private) of a specific budget element.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
    Returns:
        200 OK: The current visibility status of the budget element.
        400 Bad Request: If token, budget name, or path is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget or element does not exist.
    """
    data = request.get_json()
    email = data.get('email')
    budget_name = data.get('budget_name')
    path = data.get('path')
    if not budget_name or not path or not email:
        return jsonify({'error': "Missing budget name or element path"}), 400

    status = get_budget_element_status(email, budget_name, path)
    if status is None:
        return jsonify({'error': "Budget element not found"}), 404

    return jsonify({'message': "Successfully retrieved budget element status", 'status': status}), 200

@element_bp.route('/api/update_budget_element_status', methods=['PUT'])
@check_required_token
def update_budget_element_status_route(email):
    """
    Updates the visibility status (public/private) of a specific budget element.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'status': New status ('public' or 'private').
    Returns:
        200 OK: If the budget element status was updated successfully.
        400 Bad Request: If token, budget name, path, or status is invalid or missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget or element does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    path = data.get('path')
    new_status = data.get('status')
    if not budget_name or not path or new_status not in ['public', 'private']:
        return jsonify({'error': "Missing budget name, path or invalid status"}), 400

    # Enforce parent-public rule for public elements
    if new_status == 'public' and path != budget_name:
        if get_budget_status(email, budget_name) != 'public':
            return jsonify({'error': "Cannot set element to public when the budget is private"}), 400

        current_path = path
        while True:
            result = get_budget_element_parent_and_status(email, budget_name, current_path)
            if not result:
                break
            parent_path, parent_status = result

            if parent_status != 'public':
                return jsonify({'error': "All parent elements must be public to set this one as public"}), 400

            if parent_path is None:
                break  # We've reached the root
            current_path = parent_path

    update_budget_element_status(email, budget_name, path, new_status)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    if new_status == 'private':
        set_all_children_private(email, budget_name, path)
    return jsonify({'message': f"Status updated to {new_status} successfully"}), 200
