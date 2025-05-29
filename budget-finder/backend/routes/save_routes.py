"""
Save routes for managing budget snapshots in a Flask application.
These routes allow users to save, retrieve, and delete budget snapshots,
as well as create new budgets from snapshots.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    generate_snapshot,
    save_budget,
    get_all_saved_budgets_for_user,
    get_specific_saved_budget,
    delete_saved_budget,
    create_budget,
    update_budget_element_amount,
    replace_keywords,
    create_budget_element,
    update_budget_element_status,
    add_income_source,
    update_budget_last_updated
)
from decorators import check_required_token

save_bp = Blueprint('save', __name__) # Save Blueprint

@save_bp.route('/api/save_budget', methods=['POST'])
@check_required_token
def save_budget_route(email):
    """
    Saves a public budget snapshot for the authenticated user.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget to save.
            - 'owner_email': Email of the budget owner.
    Returns:
        201 Created: If the budget snapshot was saved successfully.
        400 Bad Request: If token or budget info is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget does not exist or is not public.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing token or budget info"}), 400

    try:
        # Create a snapshot of the public budget
        snapshot = generate_snapshot(owner_email, budget_name)
        save_budget(email, budget_name, owner_email, snapshot)
        return jsonify({'message': "Budget snapshot saved"}), 201

    except Exception as e:
        print("Snapshot saving error:", e)
        return jsonify({'error': "Could not retrieve budget snapshot"}), 500

@save_bp.route('/api/get_saved_budgets', methods=['GET'])
@check_required_token
def get_saved_budgets_route(email):
    """
    Retrieves all saved budget snapshots for the authenticated user.
    Requires:
        'Authorization' header with a valid token.
    Returns:
        200 OK: A list of saved budgets.
        400 Bad Request: If the token is missing.
        401 Unauthorized: If the token is invalid.
    """
    saved = get_all_saved_budgets_for_user(email)

    return jsonify({'saved_budgets': saved}), 200

@save_bp.route('/api/get_saved_budget', methods=['GET'])
@check_required_token
def get_saved_budget_route(email):
    """
    Retrieves a specific saved budget snapshot for the authenticated user.
    Requires:
        'Authorization' header with a valid token.
        Query parameters:
            - 'original_owner_email': Email of the original budget owner.
            - 'original_budget_name': Name of the original budget.
    Returns:
        200 OK: The saved budget snapshot.
        400 Bad Request: If token or parameters are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the saved budget does not exist.
    """
    original_owner_email = request.args.get('original_owner_email')
    original_budget_name = request.args.get('original_budget_name')
    if not original_owner_email or not original_budget_name:
        return jsonify({'error': "Missing token or parameters"}), 400

    snapshot = get_specific_saved_budget(email, original_owner_email, original_budget_name)
    if snapshot is None:
        return jsonify({'error': "Saved budget not found"}), 404

    print(snapshot)
    return jsonify({'snapshot': snapshot}), 200

@save_bp.route('/api/delete_saved_budget', methods=['DELETE'])
@check_required_token
def delete_saved_budget_route(email):
    """
    Deletes a saved budget snapshot for the authenticated user.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'original_owner_email': Email of the original budget owner.
            - 'original_budget_name': Name of the original budget.
    Returns:
        200 OK: If the saved budget was deleted successfully.
        400 Bad Request: If token or budget info is missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the saved budget does not exist.
    """
    data = request.get_json()
    original_owner_email = data.get('original_owner_email')
    original_budget_name = data.get('original_budget_name')
    if not original_owner_email or not original_budget_name:
        return jsonify({'error': "Missing token or budget info"}), 400

    success = delete_saved_budget(email, original_owner_email, original_budget_name)
    if not success:
        return jsonify({'error': "Saved budget not found"}), 404

    return jsonify({'message': "Saved budget deleted successfully"}), 200

@save_bp.route('/api/save_from_snapshot', methods=['POST'])
@check_required_token
def save_from_snapshot(email):
    """
    Creates a new budget from a snapshot.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'new_name': Name of the new budget.
            - 'snapshot': The snapshot data to save.
    Returns:
        200 OK: If the budget was saved successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        500 Internal Server Error: If there was an error creating the budget.
    """
    data = request.get_json()
    new_name = data.get('new_name')
    snapshot = data.get('snapshot')

    if not new_name or not snapshot:
        return jsonify({'error': "Missing required data"}), 400

    try:
        create_budget(email, new_name) # Create the new budget
    except Exception as e:
        print("Error creating budget:", e)
        return jsonify({'error': "Budget with this name already exist"}), 500

    try:
        # Set the root amount and keywords
        update_budget_element_amount(email, new_name, new_name, snapshot['amount'])
        replace_keywords(email, new_name, snapshot.get('keywords', []))

        # Add elements
        for el in snapshot.get('elements', []):
            if el['path'] == snapshot['budget_name']:
                continue  # Skip root element
            new_path = el['path'].replace(snapshot['budget_name'], new_name, 1)
            new_parent_path = el['parent_path'].replace(snapshot['budget_name'], new_name, 1) if el['parent_path'] else None
            create_budget_element(email, new_name, el['name'], el['amount'], new_path, new_parent_path)
            update_budget_element_status(email, new_name, new_path, 'private')

        # Add income sources
        for inc in snapshot.get('income_sources', []):
            new_path = inc['path'].replace(snapshot['budget_name'], new_name, 1)
            add_income_source(email, new_name, new_path, inc['source_name'], inc['amount'])

        # Update last modified
        update_budget_last_updated(email, new_name)

        return jsonify({'message': "Budget saved successfully"}), 200

    except Exception as e:
        print('Error saving from snapshot:', e)
        return jsonify({'error': "Server error while saving budget"}), 500
