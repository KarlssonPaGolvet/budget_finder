from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room
from db_utils import *
import bcrypt
from functools import wraps

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# --- Decorators ---
def check_required_token(func):
    """
    Decorator to check if the request contains a valid token in the Authorization header.
    If the token is valid, it retrieves the user's email and passes it to the wrapped function.
    If the token is missing or invalid, it returns an error response.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        """
        Retrieves the token from the request headers and validates it.
        If valid, retrieves the user's email and calls the wrapped function.
        """
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': "Missing token"}), 400
        email = get_email_by_token(token)
        if not email:
            return jsonify({'error': "Invalid token"}), 401
        return func(email, *args, **kwargs)
    return wrapper

def check_optional_token(func):
    """
    Decorator to check if the request contains a valid token in the Authorization header.
    If the token is valid, it retrieves the user's email and passes it to the wrapped function.
    If the token is missing or invalid, it calls the wrapped function with None as the email.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        """
        Retrieves the token from the request headers and validates it.
        If valid, retrieves the user's email and calls the wrapped function.
        If invalid or missing, calls the wrapped function with None as the email.
        """
        token = request.headers.get('Authorization')
        email = get_email_by_token(token) if token else None
        return func(email, *args, **kwargs)  # email is None if not logged in
    return wrapper

# --- Request functions ---

@app.route('/api/sign_up', methods=['POST'])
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

    insert_user(email, username, password)
    return jsonify({'message': "Successfully created a new user"}), 201

@app.route('/api/sign_in', methods=['POST'])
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
    insert_token(email, token)

    return jsonify({'data': token, 'message': "Successfully signed in"}), 200

@app.route('/api/sign_out', methods=['DELETE'])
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

@app.route('/api/get_user_data', methods=['GET'])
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

@app.route('/api/update_username', methods=['PUT'])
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

    update_username_db(email, new_username)
    return jsonify({'message': "Username updated successfully"}), 200

@app.route('/api/update_password', methods=['PUT'])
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

    update_password_db(email, new_password)
    return jsonify({'message': "Password updated successfully"}), 200

@app.route('/api/create_budget', methods=['POST'])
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

@app.route('/api/get_budgets', methods=['GET'])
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

@app.route('/api/delete_budget', methods=['DELETE'])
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

@app.route('/api/create_budget_element', methods=['POST'])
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

    insert_budget_element(email, budget_name, element_name, amount, path, parent_path)
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': "Budget element created successfully"}), 201

@app.route('/api/get_budget_elements_by_parent', methods=['POST'])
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

@app.route('/api/delete_budget_element', methods=['DELETE'])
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

    delete_budget_element_recursive(email, budget_name, path)
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': f"Budget element '{path}' and all its children deleted successfully"}), 200

@app.route('/api/update_budget_element_amount', methods=['PUT'])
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

    update_budget_element_amount_db(email, budget_name, path, new_amount)

    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': f"Amount for budget element '{path}' updated successfully"}), 200

@app.route('/api/get_budget_element_amount', methods=['POST'])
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

@app.route('/api/replace_keywords', methods=['PUT'])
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

        socketio.emit('budget_updated', {
            'budget_name': budget_name,
            'owner_email': email
        }, to=f'{email}:{budget_name}')
        return jsonify({'message': "Keywords replaced successfully"}), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/get_keywords', methods=['POST'])
@check_optional_token
def get_keywords_route(requester_email):
    """
    Retrieves the keywords associated with a specific budget.
    Requires:
        'Authorization' header with optional token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: If the keywords were retrieved successfully.
        400 Bad Request: If required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget does not exist.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    return jsonify({'message': "Keywords retrieved successfully", 'keywords': get_keywords(requester_email, owner_email, budget_name)}), 200

@app.route('/api/update_budget_status', methods=['PUT'])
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

@app.route('/api/get_budget_status', methods=['POST'])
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

@app.route('/api/get_budget_element_status', methods=['POST'])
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

@app.route('/api/get_budget_element_status_from_email', methods=['POST'])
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

@app.route('/api/update_budget_element_status', methods=['PUT'])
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
            result = get_element_parent_and_status(email, budget_name, current_path)
            if not result:
                break
            parent_path, parent_status = result

            if parent_status != 'public':
                return jsonify({'error': "All parent elements must be public to set this one as public"}), 400

            if parent_path is None:
                break  # We've reached the root
            current_path = parent_path

    update_budget_element_status(email, budget_name, path, new_status)
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    if new_status == 'private':
        set_all_children_private(email, budget_name, path)
    return jsonify({'message': f"Status updated to {new_status} successfully"}), 200

@app.route('/api/add_income_source', methods=['POST'])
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
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')
    return jsonify({'message': "Income source added successfully"}), 201

@app.route('/api/get_income_sources', methods=['POST'])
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

@app.route('/api/delete_income_source', methods=['DELETE'])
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
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')
    return jsonify({'message': "Income source deleted successfully"}), 200

@app.route('/api/search_budgets', methods=['POST'])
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

@app.route('/api/public_budget_owner')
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

@app.route('/api/get_public_budget_data', methods=['POST'])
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

@app.route('/api/public_budget_owner_username', methods=['POST'])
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

@app.route('/api/update_last_changed', methods=['PUT'])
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

@app.route('/api/get_last_updated', methods=['GET'])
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

@app.route('/api/add_review', methods=['POST'])
@check_required_token
def add_review_route(reviewer_email):
    """
    Adds a review for a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
            - 'rating': Rating given by the reviewer (1-5).
            - 'text': Review text.
    Returns:
        201 Created: If the review was added successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    rating = data.get('rating')
    text = data.get('text')
    if not budget_name or not owner_email or rating is None or text is None:
        return jsonify({'error': "Missing required fields"}), 400

    add_budget_review(owner_email, budget_name, reviewer_email, rating, text)
    socketio.emit('review_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, room=f'{owner_email}:{budget_name}')
    return jsonify({'message': "Review submitted successfully"}), 201

@app.route('/api/delete_review', methods=['DELETE'])
@check_required_token
def delete_review_route(reviewer_email):
    """
    Deletes a review for a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: If the review was deleted successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        403 Forbidden: If the user is not authorized to delete this review.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing required fields"}), 400

    deleted = delete_budget_review(owner_email, budget_name, reviewer_email)
    if deleted:
        socketio.emit('review_deleted', {
            'budget_name': budget_name,
            'owner_email': owner_email
        }, to=f'{owner_email}:{budget_name}')
        return jsonify({'message': "Review deleted successfully"}), 200

    return jsonify({'error': "You are not authorized to delete this review"}), 403

@app.route('/api/get_reviews', methods=['GET'])
def get_reviews_route():
    """
    Retrieves all reviews for a specific budget.
    Requires:
        Query parameters:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: A list of reviews.
        400 Bad Request: If required parameters are missing.
        404 Not Found: If the budget does not exist or is not public.
    """
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    reviews = get_budget_reviews(owner_email, budget_name)
    return jsonify({'message': "Reviews retrieved successfully", 'reviews': reviews}), 200

@app.route('/api/get_review', methods=['GET'])
@check_required_token
def get_review_route(reviewer_email):
    """
    Retrieves a specific review for a budget.
    Requires:
        'Authorization' header with a valid token.
        Query parameters:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: The review details.
        400 Bad Request: If token or parameters are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the review does not exist.
    """
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    review = get_specific_budget_review(owner_email, budget_name, reviewer_email)
    if review:
        return jsonify({'message': "Review retrieved successfully", 'review': review}), 200

    return jsonify({'error': "Review not found"}), 404

@app.route('/api/get_average_rating', methods=['GET'])
def get_average_rating():
    """
    Retrieves the average rating for a specific budget.
    Requires:
        Query parameters:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: The average rating.
        400 Bad Request: If required parameters are missing.
        404 Not Found: If the budget does not exist or is not public.
    """
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    rating = get_average_rating_for_budget(owner_email, budget_name)
    return jsonify({'average_rating': rating}), 200

@app.route('/api/save_budget', methods=['POST'])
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
        snapshot = generate_public_budget_snapshot(owner_email, budget_name)
        save_public_budget_snapshot(email, budget_name, owner_email, snapshot)
        return jsonify({'message': "Budget snapshot saved"}), 201

    except Exception as e:
        print("Snapshot saving error:", e)
        return jsonify({'error': "Could not retrieve budget snapshot"}), 500

@app.route('/api/get_saved_budgets', methods=['GET'])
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

@app.route('/api/get_saved_budget', methods=['GET'])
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

@app.route('/api/delete_saved_budget', methods=['DELETE'])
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

@socketio.on('join_budget')
def handle_join_budget(data):
    """
    Handles the socket event to join a specific budget room.
    Expects:
        - 'budget_name': Name of the budget.
        - 'owner_email': Email of the budget owner.
    """
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    if budget_name and owner_email:
        room = f'{owner_email}:{budget_name}'
        join_room(room)

@app.route('/api/save_from_snapshot', methods=['POST'])
@check_required_token
def save_from_snapshot(email):
    """
    Saves a new budget from a snapshot.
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
        update_budget_element_amount_db(email, new_name, new_name, snapshot['amount'])
        replace_keywords(email, new_name, snapshot.get('keywords', []))

        # Add elements
        for el in snapshot.get('elements', []):
            if el['path'] == snapshot['budget_name']:
                continue  # Skip root element
            new_path = el['path'].replace(snapshot['budget_name'], new_name, 1)
            new_parent_path = el['parent_path'].replace(snapshot['budget_name'], new_name, 1) if el['parent_path'] else None
            insert_budget_element(email, new_name, el['name'], el['amount'], new_path, new_parent_path)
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

# Viewer and Editor Management Routes

@app.route('/api/add_viewer', methods=['POST'])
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


@app.route('/api/add_editor', methods=['POST'])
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


@app.route('/api/get_budgets_for_viewer', methods=['GET'])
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


@app.route('/api/get_budgets_for_editor', methods=['GET'])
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


@app.route('/api/get_viewers', methods=['POST'])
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


@app.route('/api/get_editors', methods=['POST'])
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


@app.route('/api/delete_viewer', methods=['DELETE'])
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


@app.route('/api/delete_editor', methods=['DELETE'])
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

@app.route('/api/leave_viewer', methods=['DELETE'])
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

@app.route('/api/leave_editor', methods=['DELETE'])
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

# Editor functions

@app.route('/api/update_budget_status_as_editor', methods=['PUT'])
@check_required_token
def update_budget_status_as_editor_route(email):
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
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    return jsonify({'message': f"Status updated to {new_status} successfully"}), 200

@app.route('/api/update_budget_element_status_as_editor', methods=['PUT'])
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
            result = get_element_parent_and_status(owner_email, budget_name, current_path)
            if not result:
                break
            parent_path, parent_status = result

            if parent_status != 'public':
                return jsonify({'error': "All parent elements must be public to set this one as public"}), 400

            if parent_path is None:
                break  # We've reached the root
            current_path = parent_path

    update_budget_element_status(owner_email, budget_name, path, new_status)
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    if new_status == 'private':
        set_all_children_private(owner_email, budget_name, path)
    return jsonify({'message': f"Status updated to {new_status} successfully"}), 200

@app.route('/api/create_budget_element_as_editor', methods=['POST'])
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

    insert_budget_element(owner_email, budget_name, element_name, amount, path, parent_path)
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    return jsonify({'message': "Budget element created successfully"}), 201

@app.route('/api/update_budget_element_amount_as_editor', methods=['PUT'])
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

    update_budget_element_amount_db(owner_email, budget_name, path, new_amount)

    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    return jsonify({'message': f"Amount for budget element '{path}' updated successfully"}), 200

@app.route('/api/delete_budget_element_as_editor', methods=['DELETE'])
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

    delete_budget_element_recursive(owner_email, budget_name, path)
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')

    return jsonify({'message': f"Budget element '{path}' and all its children deleted successfully"}), 200

@app.route('/api/replace_keywords_as_editor', methods=['PUT'])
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

        socketio.emit('budget_updated', {
            'budget_name': budget_name,
            'owner_email': owner_email
        }, to=f'{owner_email}:{budget_name}')
        return jsonify({'message': "Keywords replaced successfully"}), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/add_income_source_as_editor', methods=['POST'])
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
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')
    return jsonify({'message': "Income source added successfully"}), 201

@app.route('/api/delete_income_source_as_editor', methods=['DELETE'])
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
    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, to=f'{owner_email}:{budget_name}')
    return jsonify({'message': "Income source deleted successfully"}), 200

@app.route('/api/update_last_changed_as_editor', methods=['PUT'])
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

if __name__ == '__main__':
    init_db()
    socketio.run(app, debug=True)
