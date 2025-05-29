
"""
Editor routes for managing budget elements and statuses.
This module provides endpoints for updating budget statuses, creating and deleting budget elements,
and managing income sources within budgets. It ensures that only authorized users can perform these 
actions.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    budget_exists,
    is_editor,
    update_budget_status,
    update_budget_element_status,
    get_budget_status,
    get_budget_element_parent_and_status,
    set_all_children_private,
    update_budget_element_amount,
    create_budget_element,
    delete_budget_element,
    replace_keywords,
    add_income_source,
    delete_income_source,
    update_budget_last_updated
)
from decorators import check_required_token
from socket_handler import socketio

editor_bp = Blueprint('editor', __name__) # Editor Blueprint

@editor_bp.route('/api/update_budget_status_as_editor', methods=['PUT'])
@check_required_token
def update_budget_status_as_editor_route(email):
    """
    Updates the visibility status (public/private) of a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
            - 'status': New status ('public' or 'private').
    Returns:
        200 OK: If the budget status was updated successfully.
        400 Bad Request: If token, budget name, owner email, or status is invalid or missing.
        401 Unauthorized: If the token is invalid.
        403 Forbidden: If the user is not an editor of the budget.
        404 Not Found: If the specified budget does not exist.
    """
    data = request.get_json()
    owner_email = data.get('owner_email')
    budget_name = data.get('budget_name')
    new_status = data.get('status')
    if not owner_email or not budget_name or new_status not in ['public', 'private']:
        return jsonify({'error': "Missing owner email, budget name or invalid status"}), 400

    if not budget_exists(owner_email, budget_name):
        return jsonify({'error': "Budget not found"}), 404

    if not is_editor(owner_email, budget_name, email):
        return jsonify({'error': "You are not authorized to edit this budget"}), 403

    update_budget_status(owner_email, budget_name, new_status)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    return jsonify({'message': f"Status updated to {new_status} successfully"}), 200

@editor_bp.route('/api/update_budget_element_status_as_editor', methods=['PUT'])
@check_required_token
def update_budget_element_status_as_editor_route(email):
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
    owner_email = data.get('owner_email')
    budget_name = data.get('budget_name')
    path = data.get('path')
    new_status = data.get('status')
    if not owner_email or not budget_name or not path or new_status not in ['public', 'private']:
        return jsonify({'error': "Missing budget name, path or invalid status"}), 400

    if not is_editor(owner_email, budget_name, email):
        return jsonify({'error': "You are not authorized to edit this budget"}), 403

    # Enforce parent-public rule for public elements
    if new_status == 'public' and path != budget_name:
        if get_budget_status(owner_email, budget_name) != 'public':
            return jsonify({'error': "Cannot set element to public when the budget is private"}), 400

        current_path = path
        while True:
            result = get_budget_element_parent_and_status(owner_email, budget_name, current_path)
            if not result:
                break
            parent_path, parent_status = result

            if parent_status != 'public':
                return jsonify({'error': "All parent elements must be public to set this one as public"}), 400

            if parent_path is None:
                break  # We've reached the root
            current_path = parent_path

    update_budget_element_status(owner_email, budget_name, path, new_status)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    if new_status == 'private':
        set_all_children_private(owner_email, budget_name, path)
    return jsonify({'message': f"Status updated to {new_status} successfully"}), 200

@editor_bp.route('/api/create_budget_element_as_editor', methods=['POST'])
@check_required_token
def create_budget_element_as_editor_route(email):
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
    owner_email = data.get('owner_email')
    budget_name = data.get('budget_name')
    element_name = data.get('element_name')
    amount = data.get('amount')
    path = data.get('path')
    parent_path = data.get('parent_path')
    if not owner_email or not budget_name or not element_name or amount is None or not path:
        return jsonify({'error': "Missing required fields"}), 400

    if not budget_exists(owner_email, budget_name):
        return jsonify({'error': "Budget not found"}), 404

    if not is_editor(owner_email, budget_name, email):
        return jsonify({'error': "You are not authorized to edit this budget"}), 403

    create_budget_element(owner_email, budget_name, element_name, amount, path, parent_path)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    return jsonify({'message': "Budget element created successfully"}), 201

@editor_bp.route('/api/update_budget_element_amount_as_editor', methods=['PUT'])
@check_required_token
def update_budget_element_amount_as_editor_route(email):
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
    owner_email = data.get('owner_email')
    budget_name = data.get('budget_name')
    path = data.get('path')
    new_amount = data.get('new_amount')
    if not owner_email or not budget_name or not path or new_amount is None:
        return jsonify({'error': "Missing owner email, budget name, element path or new amount"}), 400

    if not is_editor(owner_email, budget_name, email):
        return jsonify({'error': "You are not authorized to edit this budget"}), 403

    update_budget_element_amount(owner_email, budget_name, path, new_amount)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    return jsonify({'message': f"Amount for budget element '{path}' updated successfully"}), 200

@editor_bp.route('/api/delete_budget_element_as_editor', methods=['DELETE'])
@check_required_token
def delete_budget_element_as_editor_route(email):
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
    owner_email = data.get('owner_email')
    path = data.get('path')
    budget_name = data.get('budget_name')
    if not owner_email or not path or not budget_name:
        return jsonify({'error': "Missing owner email, element path or budget name"}), 400

    if not is_editor(owner_email, budget_name, email):
        return jsonify({'error': "You are not authorized to edit this budget"}), 403

    delete_budget_element(owner_email, budget_name, path)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    return jsonify({'message': f"Budget element '{path}' and all its children deleted successfully"}), 200

@editor_bp.route('/api/replace_keywords_as_editor', methods=['PUT'])
@check_required_token
def replace_keywords_as_editor_route(email):
    """
    Replaces the keywords associated with a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'keywords': List of new keywords to assign.
    Returns:
        200 OK: If the keywords were replaced successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget does not exist.
    """
    data = request.get_json()
    owner_email = data.get('owner_email')
    budget_name = data.get('budget_name')
    keywords = data.get('keywords')
    if not owner_email or not budget_name or not isinstance(keywords, list):
        return jsonify({'error': "Missing owner email, budget name or keywords"}), 400

    if not budget_exists(owner_email, budget_name):
        return jsonify({'error': "Budget not found"}), 404

    if not is_editor(owner_email, budget_name, email):
        return jsonify({'error': "You are not authorized to edit this budget"}), 403

    try:
        replace_keywords(owner_email, budget_name, keywords)

        # Socket.io event to notify clients about the budget update
        socketio.emit('budget_updated', {
            'budget_name': budget_name,
            'owner_email': owner_email
        }, to=f'{owner_email}:{budget_name}')
        return jsonify({'message': "Keywords replaced successfully"}), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@editor_bp.route('/api/add_income_source_as_editor', methods=['POST'])
@check_required_token
def add_income_source_as_editor_route(email):
    """
    Adds a new income source to a specific budget element.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'source_name': Name of the income source.
            - 'amount': Amount associated with the income source.
    Returns:
        201 Created: If the income source was added successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget or element does not exist.
    """
    data = request.get_json()
    owner_email = data.get('owner_email')
    budget_name = data.get('budget_name')
    path = data.get('path')
    source_name = data.get('source_name')
    amount = data.get('amount')
    if not owner_email or not budget_name or not path or not source_name or amount is None:
        return jsonify({'error': "Missing required fields"}), 400

    if not is_editor(owner_email, budget_name, email):
        return jsonify({'error': "You are not authorized to edit this budget"}), 403

    add_income_source(owner_email, budget_name, path, source_name, amount)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')
    return jsonify({'message': "Income source added successfully"}), 201

@editor_bp.route('/api/delete_income_source_as_editor', methods=['DELETE'])
@check_required_token
def delete_income_source_as_editor_route(email):
    """
    Deletes a specific income source from a budget element.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'source_name': Name of the income source to delete.
    Returns:
        200 OK: If the income source was deleted successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget or income source does not exist.
    """
    data = request.get_json()
    owner_email = data.get('owner_email')
    budget_name = data.get('budget_name')
    path = data.get('path')
    source_name = data.get('source_name')
    if not owner_email or not budget_name or not path or not source_name:
        return jsonify({'error': "Missing required fields"}), 400

    if not is_editor(owner_email, budget_name, email):
        return jsonify({'error': "You are not authorized to edit this budget"}), 403

    delete_income_source(owner_email, budget_name, path, source_name)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')
    return jsonify({'message': "Income source deleted successfully"}), 200

@editor_bp.route('/api/update_last_changed_as_editor', methods=['PUT'])
@check_required_token
def update_last_updated_as_editor_route(email):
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
    owner_email = request.get_json().get('owner_email')
    if not budget_name:
        return jsonify({'error': "Missing budget name"}), 400

    if not is_editor(owner_email, budget_name, email):
        return jsonify({'error': "You are not authorized to edit this budget"}), 403

    if not update_budget_last_updated(owner_email, budget_name):
        return jsonify({'error': "You do not own this budget"}), 403

    return jsonify({'message': "Last modified timestamp updated successfully"}), 200
