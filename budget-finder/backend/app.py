import sqlite3
from flask import Flask, request, jsonify
from flask_cors import CORS
import database_helper

app = Flask(__name__)
CORS(app)

DATABASE = 'database.db'

def init_db():
    with sqlite3.connect(DATABASE) as db:
        with open('schema.sql', 'r') as f:
            db.executescript(f.read())

def replace_keywords(email, budget_name, new_keywords):
    if len(new_keywords) > 10:
        raise ValueError("Maximum of 10 keywords allowed.")

    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()

        # Delete existing keywords
        cursor.execute("""
            DELETE FROM budget_keywords
            WHERE user_email = ? AND budget_name = ?
        """, (email, budget_name))

        # Insert new keywords
        for keyword in new_keywords:
            if keyword.strip():  # Avoid empty strings
                cursor.execute("""
                    INSERT INTO budget_keywords (user_email, budget_name, keyword)
                    VALUES (?, ?, ?)
                """, (email, budget_name, keyword.strip()))

        db.commit()


@app.route('/api/sign_up', methods=['POST'])
def add_user():
    data = request.get_json()
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')

    if not email or not username or not password:
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Check if email exists
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            if cursor.fetchone():
                return jsonify({'error': 'Email already exists'}), 200
            
            # Check if username exists
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            if cursor.fetchone():
                return jsonify({'error': 'Username already taken'}), 20

            # Insert new user
            cursor.execute(
                "INSERT INTO users (email, username, password) VALUES (?, ?, ?)",
                (email, username, password)
            )
            db.commit()
            return jsonify({'message': 'User created successfully'}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/api/sign_in', methods=['POST'])
def sign_in():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Check if email exists
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            if not cursor.fetchone():
                return jsonify({'error': 'Wrong email or password'}), 400
            
            # Check if password exists
            cursor.execute("SELECT * FROM users WHERE password = ?", (password,))
            if not cursor.fetchone():
                return jsonify({'error': 'Wrong email or password'}), 400
            

            cursor.execute("SELECT * FROM logged_in_users WHERE email = ?", (email,))
            if not cursor.fetchone():
                token = database_helper.generate_token()

                # Insert new user
                cursor.execute(
                    "INSERT INTO logged_in_users (email, token) VALUES (?, ?)",
                    (email, token)
                )
                db.commit()
            return jsonify({'data': token, 'message': 'User successfully signed in'}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete', methods=['DELETE'])
def delete_user():
    token = request.headers.get('Authorization')

    if not token:
        return jsonify({'error': 'Error occured'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Check if user exists
            cursor.execute("SELECT * FROM logged_in_users WHERE token = ?", (token,))
            existing_user = cursor.fetchone()

            if not existing_user:
                return jsonify({'error': 'User not found'}), 404

            # Delete the user
            cursor.execute("DELETE FROM logged_in_users WHERE token = ?", (token,))
            db.commit()
            
            return jsonify({'message': f'User with email {existing_user[0]} has been deleted successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_user_data', methods=['GET'])
def get_user_data():
    token = request.headers.get('Authorization')
    print(token)
    if not token:
        return jsonify({'error': 'Token required'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Find email linked to token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()

            # Token is invalid
            if not result:
                return jsonify({'error': 'Invalid token'}), 401

            email = result[0]

            # Get email and username of the user
            cursor.execute("SELECT email, username FROM users WHERE email = ?", (email,))
            user = cursor.fetchone()

            # User not found
            if not user:
                return jsonify({'error': 'User not found'}), 404

            return jsonify({
                'email': user[0],
                'username': user[1]
            }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update_username', methods=['PUT'])
def update_username():
    token = request.headers.get('Authorization')
    new_username = request.json.get('username')  # Get the new username from the request body

    if not token:
        return jsonify({'error': 'Token required'}), 400
    if not new_username:
        return jsonify({'error': 'New username is required'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Find email linked to token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()

            # Token is invalid
            if not result:
                return jsonify({'error': 'Invalid token'}), 401

            email = result[0]

            # Check if the new username already exists
            cursor.execute("SELECT * FROM users WHERE username = ?", (new_username,))
            if cursor.fetchone():
                return jsonify({'error': 'Username already taken'}), 400

            # Update the username in the 'users' table
            cursor.execute("UPDATE users SET username = ? WHERE email = ?", (new_username, email))
            db.commit()

            return jsonify({'message': 'Username updated successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update_password', methods=['PUT'])
def update_password():
    token = request.headers.get('Authorization')
    new_password = request.json.get('new_password')
    old_password = request.json.get('old_password')

    if not token:
        return jsonify({'error': 'Token required'}), 400
    if not new_password:
        return jsonify({'error': 'New password is required'}), 400
    if not old_password:
        return jsonify({'error': 'Old password is required'}), 400
    if new_password == old_password:
        return jsonify({'error': 'New password cannot be the same as old password'}), 400
    
    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Find email linked to token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()

            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]
            
            # Find password linked to email
            cursor.execute("SELECT password FROM users WHERE email = ?", (email,))
            result = cursor.fetchone()

            # User not found
            if not result:
                return jsonify({'error': 'User not found'}), 404
            password = result[0]

            # Check if the old password matches is correct
            if password != old_password:
                return jsonify({'error': 'Old password is incorrect'}), 400

            # Update the username in the 'users' table
            cursor.execute("UPDATE users SET password = ? WHERE email = ?", (new_password, email))
            db.commit()
            return jsonify({'message': 'Username updated successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/create_budget', methods=['POST'])
def create_budget():
    token = request.headers.get('Authorization')
    budget_name = request.json.get('budget_name')
    if not token or not budget_name:
        return jsonify({'error': 'Missing token or budget name'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Insert into budgets
            cursor.execute("INSERT INTO budgets (user_email, name) VALUES (?, ?)", (email, budget_name))

            # Insert top-level budget_element (same name as budget)
            cursor.execute("""
                INSERT INTO budget_elements (user_email, budget_name, name, amount, parent_name)
                VALUES (?, ?, ?, ?, ?)
            """, (email, budget_name, budget_name, 0, None))

            db.commit()
            return jsonify({'message': 'Budget and top-level element created successfully'}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

    
@app.route('/api/get_budgets', methods=['GET'])
def get_budgets():
    token = request.headers.get('Authorization')
    return_list = []
    if not token:
        return jsonify({'error': 'Token required'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Get budgets for the user
            cursor.execute("SELECT name FROM budgets WHERE user_email = ?", (email,))
            budgets = cursor.fetchall()
            for budget in budgets:
                return_list.append(budget[0])

            return jsonify({'budgets': return_list}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/api/delete_budget', methods=['DELETE'])
def delete_budget():
    token = request.headers.get('Authorization')
    budget_name = request.json.get('budget_name')

    if not token or not budget_name:
        return jsonify({'error': 'Missing token or budget name'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Delete all budget_elements associated with this budget
            cursor.execute("""
                DELETE FROM budget_elements 
                WHERE user_email = ? AND budget_name = ?
            """, (email, budget_name))

            # Delete the budget itself
            cursor.execute("""
                DELETE FROM budgets 
                WHERE user_email = ? AND name = ?
            """, (email, budget_name))

            db.commit()
            return jsonify({'message': 'Budget and its elements deleted successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/create_budget_element', methods=['POST'])
def create_budget_element():
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    element_name = data.get('element_name')
    amount = data.get('amount')
    parent_name = data.get('parent_name')  # This can be None for top-level elements

    if not token or not budget_name or not element_name or amount is None:
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Check if the budget exists for this user
            cursor.execute("SELECT * FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
            if not cursor.fetchone():
                return jsonify({'error': 'Budget not found'}), 404

            # Insert new budget element into the 'budget_elements' table
            cursor.execute("""
                INSERT INTO budget_elements (user_email, budget_name, name, amount, parent_name)
                VALUES (?, ?, ?, ?, ?)
            """, (email, budget_name, element_name, amount, parent_name))

            db.commit()
            return jsonify({'message': 'Budget element created successfully'}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/get_budget_elements_by_parent', methods=['POST'])
def get_budget_elements_by_parent():
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    parent_name = data.get('parent_name')

    if not token or not budget_name or parent_name is None:
        return jsonify({'error': 'Missing token, budget name, or parent name'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Fetch budget elements with the given parent_name
            cursor.execute("""
                SELECT name, amount, parent_name, status FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND parent_name = ?
            """, (email, budget_name, parent_name))

            elements = cursor.fetchall()

            return jsonify({
                'elements': [
                    {'name': name, 'amount': amount, 'parent_name': parent, 'status': status}
                    for name, amount, parent, status in elements
                ]
            }), 200


    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete_budget_element', methods=['DELETE'])
def delete_budget_element():
    token = request.headers.get('Authorization')
    element_name = request.json.get('element_name')
    budget_name = request.json.get('budget_name')

    if not token or not element_name or not budget_name:
        return jsonify({'error': 'Missing token, element name, or budget name'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Recursive function to delete child elements
            def delete_children(element_name):
                # Fetch all children of the given element
                cursor.execute("""
                    SELECT name FROM budget_elements
                    WHERE user_email = ? AND budget_name = ? AND parent_name = ?
                """, (email, budget_name, element_name))
                children = cursor.fetchall()

                for child in children:
                    child_name = child[0]
                    # Recursively delete each child
                    delete_children(child_name)

                    # Delete the child element
                    cursor.execute("""
                        DELETE FROM budget_elements
                        WHERE user_email = ? AND budget_name = ? AND name = ?
                    """, (email, budget_name, child_name))

            # Start by deleting all child elements of the given element
            delete_children(element_name)

            # Finally, delete the parent element
            cursor.execute("""
                DELETE FROM budget_elements 
                WHERE user_email = ? AND budget_name = ? AND name = ?
            """, (email, budget_name, element_name))

            db.commit()
            return jsonify({'message': f'Budget element "{element_name}" and all its children deleted successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update_budget_element_amount', methods=['PUT'])
def update_budget_element_amount():
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    element_name = data.get('element_name')
    new_amount = data.get('new_amount')

    if not token or not budget_name or not element_name or new_amount is None:
        return jsonify({'error': 'Missing token, budget name, element name, or new amount'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Update the budget element's amount
            cursor.execute("""
                UPDATE budget_elements 
                SET amount = ? 
                WHERE user_email = ? AND budget_name = ? AND name = ?
            """, (new_amount, email, budget_name, element_name))

            db.commit()
            
            return jsonify({'message': f'Amount for budget element "{element_name}" updated successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_budget_element_amount', methods=['POST'])
def get_budget_element_amount():
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    element_name = data.get('element_name')

    if not token or not budget_name or not element_name:
        return jsonify({'error': 'Missing token, budget name, or element name'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            cursor.execute("""
                SELECT amount FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND name = ?
            """, (email, budget_name, element_name))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Budget element not found'}), 404

            amount = result[0]
            return jsonify({'amount': amount}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/replace_keywords', methods=['PUT'])
def api_replace_keywords():
    token = request.headers.get('Authorization')
    data = request.json
    budget_name = data.get('budget_name')
    keywords = data.get('keywords')

    if not token or not budget_name or not isinstance(keywords, list):
        return jsonify({'error': 'Missing token, budget name, or keywords list'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Check if the budget exists for this user
            cursor.execute("SELECT 1 FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
            if not cursor.fetchone():
                return jsonify({'error': 'Budget not found'}), 404

            # Replace the keywords
            replace_keywords(email, budget_name, keywords)

            return jsonify({'message': 'Keywords replaced successfully'}), 200

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_keywords', methods=['POST'])
def get_keywords():
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')

    if not token or not budget_name:
        return jsonify({'error': 'Missing token or budget name'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Check that the budget exists
            cursor.execute("SELECT 1 FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
            if not cursor.fetchone():
                return jsonify({'error': 'Budget not found'}), 404

            # Get keywords
            cursor.execute("""
                SELECT keyword FROM budget_keywords
                WHERE user_email = ? AND budget_name = ?
            """, (email, budget_name))
            keywords = [row[0] for row in cursor.fetchall()]

            return jsonify({'keywords': keywords}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update_budget_status', methods=['PUT'])
def update_budget_status():
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    new_status = data.get('status')

    if not token or not budget_name or new_status not in ['public', 'private']:
        return jsonify({'error': 'Missing token, budget name, or invalid status'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Check if the budget exists
            cursor.execute("SELECT 1 FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
            if not cursor.fetchone():
                return jsonify({'error': 'Budget not found'}), 404

            # Update the status
            cursor.execute("""
                UPDATE budgets
                SET status = ?
                WHERE user_email = ? AND name = ?
            """, (new_status, email, budget_name))

            db.commit()
            return jsonify({'message': f'Status updated to {new_status} successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_budget_status', methods=['POST'])
def get_budget_status():
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')

    if not token or not budget_name:
        return jsonify({'error': 'Missing token or budget name'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            # Get user email from token
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Get the budget status
            cursor.execute("""
                SELECT status FROM budgets
                WHERE user_email = ? AND name = ?
            """, (email, budget_name))
            result = cursor.fetchone()

            if not result:
                return jsonify({'error': 'Budget not found'}), 404

            return jsonify({'status': result[0]}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_budget_element_status', methods=['POST'])
def get_budget_element_status():
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    element_name = data.get('element_name')

    if not token or not budget_name or not element_name:
        return jsonify({'error': 'Missing token, budget name, or element name'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()

            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            cursor.execute("""
                SELECT status FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND name = ?
            """, (email, budget_name, element_name))
            result = cursor.fetchone()

            if not result:
                return jsonify({'error': 'Budget element not found'}), 404

            return jsonify({'status': result[0]}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update_budget_element_status', methods=['PUT'])
def update_budget_element_status():
    token = request.headers.get('Authorization')
    data = request.get_json()
    budget_name = data.get('budget_name')
    element_name = data.get('element_name')
    new_status = data.get('status')

    if not token or not budget_name or not element_name or new_status not in ['public', 'private']:
        return jsonify({'error': 'Missing token, budget name, element name, or invalid status'}), 400

    try:
        with sqlite3.connect(DATABASE) as db:
            cursor = db.cursor()
            cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                return jsonify({'error': 'Invalid token'}), 401
            email = result[0]

            # Fetch current budget status
            cursor.execute("""
                SELECT status FROM budgets WHERE user_email = ? AND name = ?
            """, (email, budget_name))
            budget_status_result = cursor.fetchone()
            if not budget_status_result:
                return jsonify({'error': 'Budget not found'}), 404
            current_budget_status = budget_status_result[0]

            # Only enforce rule for non-root elements
            if new_status == 'public' and element_name != budget_name:
                if current_budget_status != 'public':
                    return jsonify({'error': 'Cannot set element to public when the budget is private'}), 400

                def check_ancestors_public(element_name):
                    cursor.execute("""
                        SELECT parent_name FROM budget_elements
                        WHERE user_email = ? AND budget_name = ? AND name = ?
                    """, (email, budget_name, element_name))
                    result = cursor.fetchone()
                    if not result:
                        print(f"Element '{element_name}' not found")
                        return False

                    current_name = result[0]  # start with parent
                    all_ancestors_public = True

                    while current_name:
                        cursor.execute("""
                            SELECT parent_name, status FROM budget_elements
                            WHERE user_email = ? AND budget_name = ? AND name = ?
                        """, (email, budget_name, current_name))
                        row = cursor.fetchone()
                        if not row:
                            print(f"Missing ancestor: {current_name}")
                            all_ancestors_public = False
                            break

                        parent_name, status = row
                        print(f"Ancestor: {current_name}, Parent: {parent_name}, Status: {status}")

                        if status != 'public':
                            print(f"Blocked by ancestor: {current_name} with status '{status}'")
                            all_ancestors_public = False
                            break

                        current_name = parent_name

                    # Always print the budget's status
                    cursor.execute("""
                        SELECT status FROM budgets
                        WHERE user_email = ? AND name = ?
                    """, (email, budget_name))
                    result = cursor.fetchone()
                    if not result:
                        print("Budget not found.")
                        return False

                    budget_status = result[0]
                    print(f"Budget status: {budget_status}")

                    if not all_ancestors_public or budget_status != 'public':
                        return False

                    return True

                if not check_ancestors_public(element_name):
                    return jsonify({'error': 'All parent elements must be public to set this one as public'}), 400

            # Update the element status
            cursor.execute("""
                UPDATE budget_elements
                SET status = ?
                WHERE user_email = ? AND budget_name = ? AND name = ?
            """, (new_status, email, budget_name, element_name))

            # If setting to private, recursively set children to private
            def set_all_children_private(parent_name):
                cursor.execute("""
                    SELECT name FROM budget_elements
                    WHERE user_email = ? AND budget_name = ? AND parent_name = ?
                """, (email, budget_name, parent_name))
                children = cursor.fetchall()
                for (child_name,) in children:
                    cursor.execute("""
                        UPDATE budget_elements
                        SET status = 'private'
                        WHERE user_email = ? AND budget_name = ? AND name = ?
                    """, (email, budget_name, child_name))
                    set_all_children_private(child_name)

            if new_status == 'private':
                set_all_children_private(element_name)

            db.commit()
            return jsonify({'message': f'Status updated to {new_status} successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    init_db()
    app.run(debug=True)