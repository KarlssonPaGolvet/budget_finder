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

            # Insert budget
            cursor.execute("INSERT INTO budgets (user_email, name) VALUES (?, ?)", (email, budget_name))

            db.commit()
            return jsonify({'message': 'Budget saved successfully'}), 201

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

            # Delete budget
            cursor.execute("DELETE FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
            db.commit()

            return jsonify({'message': 'Budget deleted successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True)