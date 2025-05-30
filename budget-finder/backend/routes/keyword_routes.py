"""
Keyword routes for managing budget keywords.
These routes allow users to replace and retrieve keywords associated with budgets.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    budget_exists,
    replace_keywords,
    get_keywords
)
from decorators import check_required_token, check_optional_token
from socket_handler import socketio

keyword_bp = Blueprint('keywords', __name__) # Keywords Blueprint

@keyword_bp.route('/api/replace_keywords', methods=['PUT'])
@check_required_token
def replace_keywords_route(email):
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
    budget_name = data.get('budget_name')
    keywords = data.get('keywords')
    if not budget_name or not isinstance(keywords, list):
        return jsonify({'error': "Missing budget name or keywords"}), 400

    if not budget_exists(email, budget_name):
        return jsonify({'error': "Budget not found"}), 404

    try:
        replace_keywords(email, budget_name, keywords)

        # Socket.io event to notify clients about the budget update
        socketio.emit('budget_updated', {
            'budget_name': budget_name,
            'owner_email': email
        }, to=f'{email}:{budget_name}')
        return jsonify({'message': "Keywords replaced successfully"}), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@keyword_bp.route('/api/get_keywords', methods=['GET'])
@check_optional_token
def get_keywords_route(requester_email):
    """
    Retrieves the keywords associated with a specific budget.
    Requires:
        'Authorization' header with optional token.
        Query parameters:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: If the keywords were retrieved successfully.
        400 Bad Request: If required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget does not exist.
    """
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    keywords = get_keywords(requester_email, owner_email, budget_name)
    return jsonify({'message': "Keywords retrieved successfully", 'keywords': keywords}), 200
