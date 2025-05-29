"""
Search routes for public budgets in a Flask application.
These routes allow users to search for public budgets by keywords,
retrieve budget owner information, and get public budget data.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    search_public_budgets_by_keywords,
    get_owner_of_public_budget,
    get_budget_element_amount,
    get_keywords,
    get_all_budget_elements_for_public_display,
    get_income_sources,
    get_public_budget_owner_username
)

search_bp = Blueprint('search', __name__)

@search_bp.route('/api/search_budgets', methods=['POST'])
def search_budgets_route():
    """
    Searches for public budgets based on a list of keywords.
    Requires:
        JSON body with:
            - 'keywords': List of keywords to search for.
    Returns:
        200 OK: If the search was successful, returns a list of matching budgets.
        400 Bad Request: If required fields are missing or invalid.
    """
    keywords = request.get_json().get('keywords')
    if not keywords or not isinstance(keywords, list):
        return jsonify({'error': "Invalid or missing keywords"}), 400

    results = search_public_budgets_by_keywords(keywords)
    return jsonify({'budgets': results}), 200

@search_bp.route('/api/public_budget_owner')
def public_budget_owner():
    """
    Retrieves the email of the owner of a public budget.
    Requires:
        Query parameters:
            - 'budget_name': Name of the budget.
    Returns:
        200 OK: If the budget exists and is public, returns the owner's email.
        400 Bad Request: If required fields are missing.
        404 Not Found: If the budget is not found or not public.
    """
    budget_name = request.args.get('budget_name')
    if not budget_name:
        return jsonify({'error': 'Missing budget name'}), 400

    owner_email = get_owner_of_public_budget(budget_name)
    if not owner_email:
        return jsonify({'error': 'Budget not found or not public'}), 404

    return jsonify({'email': owner_email}), 200

@search_bp.route('/api/get_public_budget_data', methods=['POST'])
def get_public_budget_data_route():
    """
    Retrieves data for a public budget, including its elements and income sources.
    Requires:
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
    Returns:
        200 OK: If the budget exists and is public, returns the budget data.
        400 Bad Request: If required fields are missing.
        403 Forbidden: If the budget is not public or the user does not have access.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    path = data.get('path')
    if not budget_name or not path:
        return jsonify({'error': "Missing budget name or path"}), 400

    owner_email = get_owner_of_public_budget(budget_name)
    if not owner_email:
        return jsonify({'error': "Budget not found or not public"}), 403

    amount = get_budget_element_amount("anonymous", owner_email, budget_name, path)
    if amount is None:
        return jsonify({'error': "Budget element not found or not public"}), 403

    keywords = get_keywords("anonymous", owner_email, budget_name)
    elements = get_all_budget_elements_for_public_display(owner_email, budget_name, path)
    income_sources = get_income_sources("anonymous", owner_email, budget_name, path)
    return jsonify({
        'amount': amount,
        'keywords': keywords,
        'elements': [
            {'name': e[0], 'amount': e[1], 'path': e[2], 'parent_path': e[3], 'status': e[4]}
            for e in elements
        ],
        'income_sources': [{'source_name': s, 'amount': a} for s, a in income_sources]
    }), 200

@search_bp.route('/api/public_budget_owner_username', methods=['POST'])
def public_budget_owner_username():
    """
    Returns the username of the owner of a public budget.
    Requires:
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: If the budget exists and is public, returns the owner's username.
        400 Bad Request: If required fields are missing.
        404 Not Found: If the budget is not found or not public.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')

    if not budget_name or not owner_email:
        return jsonify({'error': 'Missing budget name or owner email'}), 400

    username = get_public_budget_owner_username(budget_name, owner_email)
    if not username:
        return jsonify({'error': 'Budget not found or not public'}), 404

    return jsonify({'email': owner_email, 'username': username}), 200
