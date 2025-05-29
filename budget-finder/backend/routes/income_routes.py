"""
Income routes for managing income sources in a budget application.
These routes allow users to add, retrieve, and delete income sources associated with 
budget elements.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    add_income_source,
    get_income_sources,
    delete_income_source
)
from decorators import check_required_token, check_optional_token
from socket_handler import socketio

income_bp = Blueprint('income', __name__) # Income Blueprint

@income_bp.route('/api/add_income_source', methods=['POST'])
@check_required_token
def add_income_source_route(email):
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
    budget_name = data.get('budget_name')
    path = data.get('path')
    source_name = data.get('source_name')
    amount = data.get('amount')
    if not budget_name or not path or not source_name or amount is None:
        return jsonify({'error': "Missing required fields"}), 400

    add_income_source(email, budget_name, path, source_name, amount)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')
    return jsonify({'message': "Income source added successfully"}), 201

@income_bp.route('/api/get_income_sources', methods=['POST'])
@check_optional_token
def get_income_sources_route(requester_email):
    """
    Retrieves all income sources for a specific budget element.
    Requires:
        'Authorization' header with optional token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: If the income sources were retrieved successfully.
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

    sources = get_income_sources(requester_email, owner_email, budget_name, path)
    return jsonify({'message': "Successfully retrieved income sources", 'income_sources': [{'source_name': s, 'amount': a} for s, a in sources]}), 200

@income_bp.route('/api/delete_income_source', methods=['DELETE'])
@check_required_token
def delete_income_source_route(email):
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
    budget_name = data.get('budget_name')
    path = data.get('path')
    source_name = data.get('source_name')
    if not budget_name or not path or not source_name:
        return jsonify({'error': "Missing required fields"}), 400

    delete_income_source(email, budget_name, path, source_name)

    # Socket.io event to notify clients about the budget update
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')
    return jsonify({'message': "Income source deleted successfully"}), 200
