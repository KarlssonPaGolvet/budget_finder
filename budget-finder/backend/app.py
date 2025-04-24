from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import database_helper

app = Flask(__name__)
CORS(app)

DB_PATH = 'database.db'

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        with open('schema.sql', 'r') as f:
            conn.executescript(f.read())

@app.route('/api/sign_up', methods=['POST'])
def add_user():
    data = request.get_json()
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')

    if not email or not username or not password:
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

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
            conn.commit()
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
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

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
                #return jsonify({'message': 'User already signed in'}), 200  # or use 409 Conflict
                token = database_helper.generate_token()
                # Insert new user
                cursor.execute(
                    "INSERT INTO logged_in_users (email, token) VALUES (?, ?)",
                    (email, token)
                )
                conn.commit()
            return jsonify({'message': 'User successfully signed in'}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete', methods=['DELETE'])
def delete_user():
    data = request.get_json()
    email = data.get('email')

    if not email:
        return jsonify({'error': 'Email is required'}), 400

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

            # Check if user exists
            cursor.execute("SELECT * FROM logged_in_users WHERE email = ?", (email,))
            existing_user = cursor.fetchone()

            if not existing_user:
                return jsonify({'error': 'User not found'}), 404

            # Delete the user
            cursor.execute("DELETE FROM logged_in_users WHERE email = ?", (email,))
            conn.commit()
            
            return jsonify({'message': f'User with email {email} has been deleted successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True)