"""
Invitation routes for managing viewers and editors in budgets.
These routes allow users to add or remove viewers and editors for specific budgets,
and retrieve lists of budgets, viewers, and editors associated with the authenticated user.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    get_user_by_email,
    add_viewer,
    add_editor,
    get_budgets_for_viewer,
    get_budgets_for_editor,
    get_viewers_for_budget,
    get_editors_for_budget,
    delete_viewer,
    delete_editor
)
from decorators import check_required_token 

invitation_bp = Blueprint('invitation', __name__) # Invitation Blueprint

@invitation_bp.route('/api/add_viewer', methods=['POST'])
@check_required_token
def add_viewer_route(email):
    """
    Adds a viewer to a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'viewer_email': Email of the viewer to add.
    Returns:
        201 Created: If the viewer was added successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    viewer_email = data.get('viewer_email')
    if not budget_name or not viewer_email:
        return jsonify({'error': "Missing budget name or viewer email"}), 400

    if get_user_by_email(viewer_email) is None:
        return jsonify({'error': "Viewer email does not exist"}), 400

    if email == viewer_email:
        return jsonify({'error': "Cannot add yourself as a viewer"}), 400

    try:
        add_viewer(email, budget_name, viewer_email)
        return jsonify({'message': "Viewer added successfully"}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@invitation_bp.route('/api/add_editor', methods=['POST'])
@check_required_token
def add_editor_route(email):
    """
    Adds an editor to a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'editor_email': Email of the editor to add.
    Returns:
        201 Created: If the editor was added successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    editor_email = data.get('editor_email')
    if not budget_name or not editor_email:
        return jsonify({'error': "Missing budget name or editor email"}), 400

    if get_user_by_email(editor_email) is None:
        return jsonify({'error': "Editor email does not exist"}), 400

    if email == editor_email:
        return jsonify({'error': "Cannot add yourself as an editor"}), 400

    try:
        add_editor(email, budget_name, editor_email)
        return jsonify({'message': "Editor added successfully"}), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@invitation_bp.route('/api/get_budgets_for_viewer', methods=['GET'])
@check_required_token
def get_budgets_for_viewer_route(email):
    """
    Retrieves all budgets that the viewer has access to.
    Requires:
        'Authorization' header with a valid token.
    Returns:
        200 OK: A list of budgets that the viewer can access.
        400 Bad Request: If the token is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the viewer has no budgets.
    """
    budgets = get_budgets_for_viewer(email)
    return jsonify({'budgets': budgets}), 200

@invitation_bp.route('/api/get_budgets_for_editor', methods=['GET'])
@check_required_token
def get_budgets_for_editor_route(email):
    """
    Retrieves all budgets that the editor has access to.
    Requires:
        'Authorization' header with a valid token.
    Returns:
        200 OK: A list of budgets that the editor can access.
        400 Bad Request: If the token is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the editor has no budgets.
    """
    budgets = get_budgets_for_editor(email)
    return jsonify({'budgets': budgets}), 200

@invitation_bp.route('/api/get_viewers', methods=['POST'])
@check_required_token
def get_viewers_route(email):
    """
    Retrieves all viewers for a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
    Returns:
        200 OK: A list of viewers for the budget.
        400 Bad Request: If token or budget name is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    if not budget_name:
        return jsonify({'error': "Missing budget name"}), 400
    viewers = get_viewers_for_budget(email, budget_name)
    return jsonify({'viewers': viewers}), 200

@invitation_bp.route('/api/get_editors', methods=['POST'])
@check_required_token
def get_editors_route(email):
    """
    Retrieves all editors for a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
    Returns:
        200 OK: A list of editors for the budget.
        400 Bad Request: If token or budget name is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    if not budget_name:
        return jsonify({'error': "Missing budget name"}), 400

    editors = get_editors_for_budget(email, budget_name)
    return jsonify({'editors': editors}), 200

@invitation_bp.route('/api/delete_viewer', methods=['DELETE'])
@check_required_token
def delete_viewer_route(email):
    """
    Deletes a viewer from a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'viewer_email': Email of the viewer to remove.
    Returns:
        200 OK: If the viewer was removed successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget or viewer does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    viewer_email = data.get('viewer_email')
    if not budget_name or not viewer_email:
        return jsonify({'error': "Missing budget name or viewer email"}), 400

    success = delete_viewer(email, budget_name, viewer_email)
    if success:
        return jsonify({'message': "Viewer removed successfully"}), 200

    return jsonify({'error': "Viewer not found"}), 404

@invitation_bp.route('/api/delete_editor', methods=['DELETE'])
@check_required_token
def delete_editor_route(email):
    """
    Deletes an editor from a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'editor_email': Email of the editor to remove.
    Returns:
        200 OK: If the editor was removed successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget or editor does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    editor_email = data.get('editor_email')
    if not budget_name or not editor_email:
        return jsonify({'error': "Missing budget name or editor email"}), 400

    success = delete_editor(email, budget_name, editor_email)
    if success:
        return jsonify({'message': "Editor removed successfully"}), 200

    return jsonify({'error': "Editor not found"}), 404

@invitation_bp.route('/api/leave_viewer', methods=['DELETE'])
@check_required_token
def leave_viewer_route(email):
    """
    Deletes a viewer from a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'viewer_email': Email of the viewer to remove.
    Returns:
        200 OK: If the viewer was removed successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget or viewer does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or viewer email"}), 400

    success = delete_viewer(owner_email, budget_name, email)
    if success:
        return jsonify({'message': "Viewer removed successfully"}), 200

    return jsonify({'error': "Viewer not found"}), 404

@invitation_bp.route('/api/leave_editor', methods=['DELETE'])
@check_required_token
def leave_editor_route(email):
    """
    Deletes a viewer from a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'viewer_email': Email of the viewer to remove.
    Returns:
        200 OK: If the viewer was removed successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget or viewer does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or viewer email"}), 400

    success = delete_editor(owner_email, budget_name, email)
    if success:
        return jsonify({'message': "Viewer removed successfully"}), 200

    return jsonify({'error': "Viewer not found"}), 404
