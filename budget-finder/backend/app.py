from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room
from database_helper import *
import bcrypt

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/api/sign_up', methods=['POST'])
def sign_up_route():
    """
    Handles user sign-up by registering a new user in the database.

    Expects:
        JSON body with 'email', 'username', and 'password'.

    Returns:
        201 Created: If the user was successfully registered.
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
    Authenticates a user and returns an access token.

    Expects:
        JSON body with 'email' and 'password'.

    Returns:
        200 OK: If login is successful, with a token in the response body.
        400 Bad Request: If required fields are missing.
        401 Unauthorized: If login credentials are incorrect.
    """
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': "Missing email or password"}), 400

    if not validate_login(email, password):
        return jsonify({'error': "Wrong email or password"}), 401

    token = get_token(email)
    if not token:
        token = generate_token()
        insert_token(email, token)

    return jsonify({'data': token, 'message': "Successfully signed in"}), 200

@app.route('/api/sign_out', methods=['DELETE'])
def sign_out_route():
    """
    Logs out a user by deleting their token from the session table.

    Requires:
        'Authorization' header with the user's token.

    Returns:
        200 OK: If the user was successfully signed out.
        401 Unauthorized: If the token is missing.
        404 Not Found: If the token is invalid or the user does not exist.
    """
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'error': "Missing token"}), 401

    email = delete_logged_in_user(token)
    if not email:
        return jsonify({'error': "User not found"}), 404

    return jsonify({'message': f"User with email {email} has been deleted successfully"}), 200

@app.route('/api/get_user_data', methods=['GET'])
def get_user_data_route():
    """
    Retrieves the authenticated user's email and username.

    Requires:
        'Authorization' header with a valid token.

    Returns:
        200 OK: On success, returns user email and username.
        400 Bad Request: If token is missing.
        401 Unauthorized: If token is invalid.
        404 Not Found: If the user does not exist.
    """
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'error': "Missing token"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    user = get_user_info(email)
    if not user:
        return jsonify({'error': "User not found"}), 404

    return jsonify({'message': "Successfully retrieved user data", 'email': user[0], 'username': user[1]}), 200

@app.route('/api/update_username', methods=['PUT'])
def update_username_route():
    """
    Updates the username of the authenticated user.

    Requires:
        'Authorization' header with a valid token.
        JSON body with 'username' (the new desired username).

    Returns:
        200 OK: If the username was successfully updated.
        400 Bad Request: If token or new username is missing, or username is already taken.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    new_username = request.json.get('username')

    if not token:
        return jsonify({'error': "Missing token"}), 400
    if not new_username:
        return jsonify({'error': "New username is required"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    if get_user_by_username(new_username):
        return jsonify({'error': "Username already taken"}), 400

    update_username_db(email, new_username)
    return jsonify({'message': "Username updated successfully"}), 200

@app.route('/api/update_password', methods=['PUT'])
def update_password_route():
    """
    Updates the password for the authenticated user.

    Requires:
        'Authorization' header with a valid token.
        JSON body with 'new_password' and 'old_password'.

    Returns:
        200 OK: If the password was updated successfully.
        400 Bad Request: If required fields are missing or new password matches old one.
        401 Unauthorized: If token is invalid.
        404 Not Found: If the user does not exist.
    """
    token = request.headers.get('Authorization')
    new_password = request.json.get('new_password')
    old_password = request.json.get('old_password')

    if not token:
        return jsonify({'error': "Missing token"}), 400
    if not new_password:
        return jsonify({'error': "New password is required"}), 400
    if not old_password:
        return jsonify({'error': "Old password is required"}), 400
    if new_password == old_password:
        return jsonify({'error': "New password cannot be the same as old password"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    current_password_hash = get_user_password(email)
    if not current_password_hash:
        return jsonify({'error': "User not found"}), 404

    if not bcrypt.checkpw(old_password.encode('utf-8'), current_password_hash.encode('utf-8')):
        return jsonify({'error': "Old password is incorrect"}), 400

    update_password_db(email, new_password)
    return jsonify({'message': "Password updated successfully"}), 200

@app.route('/api/create_budget', methods=['POST'])
def create_new_budget_route():
    """
    Creates a new budget for the authenticated user and adds a top-level element with the same name.

    Requires:
        'Authorization' header with a valid token.
        JSON body with 'budget_name'.

    Returns:
        201 Created: If the budget was successfully created.
        400 Bad Request: If token or budget name is missing.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    name = request.json.get('budget_name')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    if not name:
        return jsonify({'error': "Missing budget name"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    create_budget(email, name)
    return jsonify({'message': "Budget created successfully"}), 201

@app.route('/api/get_budgets', methods=['GET'])
def get_budgets_route():
    """
    Retrieves all budget names associated with the authenticated user.

    Requires:
        'Authorization' header with a valid token.

    Returns:
        200 OK: A list of budget names.
        400 Bad Request: If the token is missing.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'error': "Missing token"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    return jsonify({'message': "Budgets retrieved successfully", 'budgets': get_user_budgets(email)}), 200

@app.route('/api/delete_budget', methods=['DELETE'])
def delete_budget_route():
    """
    Deletes a specified budget and all its elements for the authenticated user.

    Requires:
        'Authorization' header with a valid token.
        JSON body with 'budget_name'.

    Returns:
        200 OK: If the budget was deleted successfully.
        400 Bad Request: If token or budget name is missing.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    budget_name = request.json.get('budget_name')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    if not budget_name:
        return jsonify({'error': "Missing budget name"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    delete_budget_and_elements(email, budget_name)
    return jsonify({'message': "Budget deleted successfully"}), 200

@app.route('/api/create_budget_element', methods=['POST'])
def create_budget_element_route():
    """
    Creates a new budget element under a specified parent in a given budget.

    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget to add the element to.
            - 'element_name': Name of the new element.
            - 'amount': Assigned amount for the element.
            - 'path': Unique path of the new element.
            - 'parent_path': Path of the parent element (None for top-level).

    Returns:
        201 Created: If the element was successfully created.
        400 Bad Request: If required fields are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget does not exist.
    """
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    element_name = data.get('element_name')
    amount = data.get('amount')
    path = data.get('path')
    parent_path = data.get('parent_path')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    if not budget_name or not element_name or amount is None or not path:
        return jsonify({'error': "Missing required fields"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    if not budget_exists(email, budget_name):
        return jsonify({'error': "Budget not found"}), 404

    insert_budget_element(email, budget_name, element_name, amount, path, parent_path)

    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': "Budget element created successfully"}), 201

@app.route('/api/get_budget_elements_by_parent', methods=['POST'])
def get_elements_by_parent_route():
    """
    Retrieves visible budget elements that are direct children of the specified parent path.

    Requires:
        'Authorization' header with optional token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'parent_path': Path of the parent element.
            - 'owner_email': Email of the budget owner.

    Returns:
        200 OK: A list of visible child elements.
        400 Bad Request: If required fields are missing.
    """
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    parent_path = data.get('parent_path')
    owner_email = data.get('owner_email')

    if not budget_name or parent_path is None or not owner_email:
        return jsonify({'error': "Missing budget name, parent path, or owner email"}), 400

    requester_email = get_email_by_token(token) if token else None

    elements = get_budget_elements_by_path(requester_email, owner_email, budget_name, parent_path)

    print(elements)
    return jsonify({'message': "Budget elements retrieved successfully", 'elements': [
        {'name': name, 'amount': amount, 'path': path, 'parent_path': parent, 'status': status}
        for name, amount, path, parent, status in elements
    ]}), 200

@app.route('/api/delete_budget_element', methods=['DELETE'])
def delete_budget_element_route():
    """
    Recursively deletes a budget element and all of its child elements.

    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the element to delete.

    Returns:
        200 OK: If the element and its children were deleted successfully.
        400 Bad Request: If token, budget name, or path is missing.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    data = request.json
    path = data.get('path')
    budget_name = data.get('budget_name')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    if not path or not budget_name:
        return jsonify({'error': "Missing element path or budget name"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    delete_budget_element_recursive(email, budget_name, path)

    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': f"Budget element '{path}' and all its children deleted successfully"}), 200

@app.route('/api/update_budget_element_amount', methods=['PUT'])
def update_budget_element_amount_route():
    """
    Updates the amount assigned to a specific budget element.

    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the element.
            - 'new_amount': New amount to assign.

    Returns:
        200 OK: If the amount was updated successfully.
        400 Bad Request: If token or any required field is missing.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    path = data.get('path')
    new_amount = data.get('new_amount')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    if not budget_name or not path or new_amount is None:
        return jsonify({'error': "Missing budget name, element path or new amount"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    update_budget_element_amount_db(email, budget_name, path, new_amount)

    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': f"Amount for budget element '{path}' updated successfully"}), 200

@app.route('/api/get_budget_element_amount', methods=['POST'])
def get_budget_element_amount_route():
    """
    Retrieves the amount assigned to a specific budget element.

    Requires:
        'Authorization' header with optional token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the element.
            - 'owner_email': Owner of the budget.

    Returns:
        200 OK: If the amount is retrieved successfully.
        400 Bad Request: If required fields are missing.
    """
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    path = data.get('path')
    owner_email = data.get('owner_email')

    if not budget_name or not path or not owner_email:
        return jsonify({'error': "Missing required fields"}), 400

    requester_email = get_email_by_token(token) if token else None

    amount = get_budget_element_amount(requester_email, owner_email, budget_name, path)
    if amount is None:
        return jsonify({'error': "Budget element not found or access denied"}), 404

    return jsonify({'message': "Budget element amount retrieved successfully", 'amount': amount}), 200

@app.route('/api/replace_keywords', methods=['PUT'])
def replace_keywords_route():
    """
    Replaces the keywords associated with a budget.

    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'keywords': List of new keywords to associate (max 10).

    Returns:
        200 OK: If keywords are successfully replaced.
        400 Bad Request: If token is missing, invalid input, or too many keywords.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the budget does not exist.
    """
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    keywords = data.get('keywords')
    if not token:
        return jsonify({'error': "Missing token"}), 400
    print("Budget name: ", budget_name)
    if not budget_name or not isinstance(keywords, list):
        return jsonify({'error': "Missing budget name or keywords"}), 400

    email = get_email_by_token(token)
    print(email)
    if not email:
        return jsonify({'error': "Invalid token"}), 401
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
def get_keywords_route():
    """
    Retrieves the list of keywords associated with a specific budget.

    Requires:
        'Authorization' header with optional token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'owner_email': Owner of the budget.

    Returns:
        200 OK: A list of keywords for the budget.
        400 Bad Request: If required fields are missing.
    """
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')

    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    requester_email = get_email_by_token(token) if token else None

    return jsonify({'message': "Keywords retrieved successfully", 'keywords': get_keywords(requester_email, owner_email, budget_name)}), 200

@app.route('/api/update_budget_status', methods=['PUT'])
def update_budget_status_route():
    """
    Updates the visibility status (public/private) of a budget.

    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'status': New status ('public' or 'private').

    Returns:
        200 OK: If the budget status was updated successfully.
        400 Bad Request: If token, budget name, or status is invalid or missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the specified budget does not exist.
    """
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    new_status = data.get('status')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    if not budget_name or new_status not in ['public', 'private']:
        return jsonify({'error': "Missing budget name or invalid status"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    if not budget_exists(email, budget_name):
        return jsonify({'error': "Budget not found"}), 404

    update_budget_status(email, budget_name, new_status)

    socketio.emit('budget_updated', {
        'budget_name': budget_name,
        'owner_email': email
    }, to=f'{email}:{budget_name}')

    return jsonify({'message': f"Status updated to {new_status} successfully"}), 200

@app.route('/api/get_budget_status', methods=['POST'])
def get_budget_status_route():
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
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    if not budget_name:
        return jsonify({'error': "Missing budget name"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    status = get_budget_status(email, budget_name)
    if status is None:
        return jsonify({'error': "Budget not found"}), 404

    return jsonify({'status': status}), 200

@app.route('/api/get_budget_element_status', methods=['POST'])
def get_budget_element_status_route():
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
        404 Not Found: If the budget element does not exist.
    """
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    path = data.get('path')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    if not budget_name or not path:
        return jsonify({'error': "Missing budget name or element path"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    status = get_budget_element_status(email, budget_name, path)
    if status is None:
        return jsonify({'error': "Budget element not found"}), 404

    return jsonify({'message': "Successfully retrieved budget element status", 'status': status}), 200

@app.route('/api/update_budget_element_status', methods=['PUT'])
def update_budget_element_status_route():
    """
    Updates the visibility status (public/private) of a specific budget element.

    Enforces hierarchical visibility rules:
    - An element cannot be set to 'public' unless all its parent elements and the budget itself are also 'public'.
    - When setting an element to 'private', all its descendants are also set to 'private'.

    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'status': New status ('public' or 'private').

    Returns:
        200 OK: If the status was updated successfully.
        400 Bad Request: If required fields are missing, invalid, or visibility rules are violated.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    path = data.get('path')
    new_status = data.get('status')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    if not budget_name or not path or new_status not in ['public', 'private']:
        return jsonify({'error': "Missing budget name, path or invalid status"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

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
def add_income_source_route():
    """
    Adds a new income source to a specific budget element.

    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'source_name': Name of the income source.
            - 'amount': Amount of income.

    Returns:
        201 Created: If the income source was added successfully.
        400 Bad Request: If any required field or token is missing.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    data = request.json

    if not token:
        return jsonify({'error': "Missing token"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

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
def get_income_sources_route():
    """
    Retrieves all income sources for a given budget element.

    Requires:
        'Authorization' header with optional token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'owner_email': Owner of the budget.

    Returns:
        200 OK: A list of income sources with their names and amounts.
        400 Bad Request: If required fields are missing.
    """
    token = request.headers.get('Authorization')
    data = request.json

    budget_name = data.get('budget_name')
    path = data.get('path')
    owner_email = data.get('owner_email')

    print(owner_email)
    if not budget_name or not path or not owner_email:
        return jsonify({'error': "Missing required fields"}), 400

    requester_email = get_email_by_token(token) if token else None

    sources = get_income_sources(requester_email, owner_email, budget_name, path)
    return jsonify({'message': "Successfully retrieved income sources", 'income_sources': [{'source_name': s, 'amount': a} for s, a in sources]}), 200

@app.route('/api/delete_income_source', methods=['DELETE'])
def delete_income_source_route():
    """
    Deletes an income source from a specific budget element.

    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'path': Path of the budget element.
            - 'source_name': Name of the income source to delete.

    Returns:
        200 OK: If the income source was deleted successfully.
        400 Bad Request: If any required field or token is missing.
        401 Unauthorized: If the token is invalid.
    """
    token = request.headers.get('Authorization')
    data = request.json

    if not token:
        return jsonify({'error': "Missing token"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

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
    Searches for public budgets that contain any of the provided keywords.

    Requires:
        JSON body with:
            - 'keywords': List of search keywords.

    Returns:
        200 OK: A list of matching public budget names.
        400 Bad Request: If keywords are missing or invalid.
    """
    data = request.get_json()
    keywords = data.get('keywords')

    if not keywords or not isinstance(keywords, list):
        return jsonify({'error': "Invalid or missing keywords"}), 400

    results = search_public_budgets_by_keywords(keywords)
    print(results)
    return jsonify({'budgets': results}), 200

@app.route('/api/public_budget_owner')
def public_budget_owner():
    """
    Returns the owner's email of a public budget.

    Query Parameters:
        - budget_name: The name of the budget to check.

    Returns:
        200 OK: If the budget exists and is public, returns the owner's email.
        400 Bad Request: If the budget name is missing.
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
    Retrieves public data for a given budget and path including:
    - amount
    - keywords
    - child elements
    - income sources

    This route does not require authentication and only returns data if the budget and relevant element are public.

    Request JSON:
        - budget_name: Name of the budget
        - path: Full path of the budget element

    Returns:
        200 OK with all public budget data if accessible.
        400 Bad Request if inputs are missing.
        403 Forbidden if budget or element is private.
        404 Not Found if data is not found.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    path = data.get('path')

    if not budget_name or not path:
        return jsonify({'error': "Missing budget name or path"}), 400

    owner_email = get_owner_of_public_budget(budget_name)
    if not owner_email:
        return jsonify({'error': "Budget not found or not public"}), 403

    amount = get_budget_element_amount("anonymous", budget_name, path)
    if amount is None:
        return jsonify({'error': "Budget element not found or not public"}), 403

    keywords = get_keywords("anonymous", budget_name)
    elements = get_all_budget_elements_for_public_display(owner_email, budget_name, path)
    income_sources = get_income_sources("anonymous", budget_name, path)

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
    Endpoint to retrieve the owner's email and username of a public budget.

    Expects a JSON payload with the following fields:
        - 'budget_name' (str): The name of the public budget.
        - 'owner_email' (str): The email address of the owner of the budget.

    Returns:
        - 200 OK with JSON containing:
            {
              'email': owner_email,
              'username': owner's username
            }
        - 400 Bad Request if 'budget_name' or 'owner_email' is missing in the request.
        - 404 Not Found if the budget does not exist or is not public.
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
def update_last_updated_route():
    """
    Updates the last updated timestamp for a specific budget to the current UTC time.

    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.

    Returns:
        200 OK: If the timestamp was updated.
        400 Bad Request: If token or budget name is missing.
        401 Unauthorized: If the token is invalid.
        403 Forbidden: If the user does not own the budget.
    """
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')

    if not token:
        return jsonify({'error': "Missing token"}), 400
    if not budget_name:
        return jsonify({'error': "Missing budget name"}), 400

    email = get_email_by_token(token)
    if not email:
        return jsonify({'error': "Invalid token"}), 401

    if not update_budget_last_updated(email, budget_name):
        return jsonify({'error': "You do not own this budget"}), 403

    return jsonify({'message': "Last modified timestamp updated successfully"}), 200


@app.route('/api/get_last_updated', methods=['GET'])
def get_last_updated_route():
    """
    Retrieves the last updated timestamp for a specific budget.

    Requires:
        Query parameters:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
        Optional:
            - 'Authorization' header: Used to verify if requester is the owner.

    Returns:
        200 OK: The last updated timestamp.
        400 Bad Request: If required parameters are missing.
        401/403/404 with appropriate errors.
    """
    token = request.headers.get('Authorization')
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')

    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    requester_email = get_email_by_token(token) if token else None

    success, message, timestamp = get_budget_last_updated(
        requester_email, owner_email, budget_name
    )

    if not success:
        status_code = 404 if message == "Budget not found" else 403
        return jsonify({'error': message}), status_code
    
    return jsonify({'message': message, 'last_updated': timestamp}), 200

@app.route('/api/add_review', methods=['POST'])
def add_review_route():
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    rating = data.get('rating')
    text = data.get('text')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    reviewer_email = get_email_by_token(token)
    if not reviewer_email:
        return jsonify({'error': "Invalid token"}), 401

    if not budget_name or not owner_email or rating is None or text is None:
        return jsonify({'error': "Missing required fields"}), 400

    add_budget_review(owner_email, budget_name, reviewer_email, rating, text)

    socketio.emit('review_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, room=f'{owner_email}:{budget_name}')
    return jsonify({'message': "Review submitted successfully"}), 201

@app.route('/api/delete_review', methods=['DELETE'])
def delete_review_route():
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    reviewer_email = get_email_by_token(token)
    if not reviewer_email:
        return jsonify({'error': "Invalid token"}), 401

    if not budget_name or not owner_email:
        return jsonify({'error': "Missing required fields"}), 400

    deleted = delete_budget_review(owner_email, budget_name, reviewer_email)
    if deleted:
        socketio.emit('review_deleted', {
            'budget_name': budget_name,
            'owner_email': owner_email
        }, to=f'{email}:{budget_name}')
        return jsonify({'message': "Review deleted successfully"}), 200
    else:
        return jsonify({'error': "You are not authorized to delete this review"}), 403

@app.route('/api/get_reviews', methods=['GET'])
def get_reviews_route():
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')

    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    reviews = get_budget_reviews(owner_email, budget_name)
    return jsonify({'message': "Reviews retrieved successfully", 'reviews': reviews}), 200

@app.route('/api/get_review', methods=['GET'])
def get_review_route():
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')
    token = request.headers.get('Authorization')

    if not token:
        return jsonify({'error': "Missing token"}), 400

    reviewer_email = get_email_by_token(token)
    if not reviewer_email:
        return jsonify({'error': "Invalid token"}), 401

    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    review = get_specific_budget_review(owner_email, budget_name, reviewer_email)
    if review:
        return jsonify({'message': "Review retrieved successfully", 'review': review}), 200
    else:
        return jsonify({'error': "Review not found"}), 404

@app.route('/api/save_budget', methods=['POST'])
def save_budget_route():
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')

    if not token or not budget_name or not owner_email:
        return jsonify({'error': "Missing token or budget info"}), 400

    user_email = get_email_by_token(token)
    if not user_email:
        return jsonify({'error': "Invalid token"}), 401

    try:
        snapshot = generate_public_budget_snapshot(owner_email, budget_name)
        save_public_budget_snapshot(user_email, budget_name, owner_email, snapshot)
        return jsonify({'message': "Budget snapshot saved"}), 201

    except Exception as e:
        print("Snapshot saving error:", e)
        return jsonify({'error': "Could not retrieve budget snapshot"}), 500

@app.route('/api/get_saved_budgets', methods=['GET'])
def get_saved_budgets_route():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'error': "Missing token"}), 400

    user_email = get_email_by_token(token)
    if not user_email:
        return jsonify({'error': "Invalid token"}), 401

    saved = get_all_saved_budgets_for_user(user_email)
    print(saved)
    return jsonify({'saved_budgets': saved}), 200

@app.route('/api/get_saved_budget', methods=['GET'])
def get_saved_budget_route():
    token = request.headers.get('Authorization')
    original_owner_email = request.args.get('original_owner_email')
    original_budget_name = request.args.get('original_budget_name')

    if not token or not original_owner_email or not original_budget_name:
        return jsonify({'error': "Missing token or parameters"}), 400

    user_email = get_email_by_token(token)
    if not user_email:
        return jsonify({'error': "Invalid token"}), 401

    snapshot = get_specific_saved_budget(user_email, original_owner_email, original_budget_name)
    print(snapshot)
    if snapshot is None:
        return jsonify({'error': "Saved budget not found"}), 404

    return jsonify({'snapshot': snapshot}), 200

@app.route('/api/delete_saved_budget', methods=['DELETE'])
def delete_saved_budget_route():
    token = request.headers.get('Authorization')
    data = request.get_json()
    original_owner_email = data.get('original_owner_email')
    original_budget_name = data.get('original_budget_name')

    if not token or not original_owner_email or not original_budget_name:
        return jsonify({'error': "Missing token or budget info"}), 400

    user_email = get_email_by_token(token)
    if not user_email:
        return jsonify({'error': "Invalid token"}), 401

    success = delete_saved_budget(user_email, original_owner_email, original_budget_name)
    if not success:
        return jsonify({'error': "Saved budget not found"}), 404

    return jsonify({'message': "Saved budget deleted successfully"}), 200

@socketio.on('join_budget')
def handle_join_budget(data):
    """
    Allows a client to join a Socket.IO room specific to a budget.

    Expected data:
        - 'budget_name': Name of the budget.
        - 'owner_email': Email of the owner.
    """
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    if budget_name and owner_email:
        room = f'{owner_email}:{budget_name}'
        join_room(room)

if __name__ == '__main__':
    init_db()
    socketio.run(app, debug=True)
