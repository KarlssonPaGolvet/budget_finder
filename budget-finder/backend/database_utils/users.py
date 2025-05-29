"""
This module defines utility functions for user sign-up, login, and management in a database.
It includes functions for retrieving user records, inserting new users, validating login 
credentials, signing out users, and managing authentication tokens.
"""
from .connection import get_db_connection
from .authorization import hash_password, check_password

def get_user_by_email(email):
    """
    Retrieves a user record from the 'users' table based on the provided email.
    Args:
        email (str): The user's email address.
    Returns:
        tuple or None: A tuple containing the user's row data, or None if not found.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        result = cursor.fetchone()
        return result
    finally:
        db.close()

def get_user_by_username(username):
    """
    Retrieves a user record from the 'users' table based on the provided username.
    Args:
        username (str): The user's username.
    Returns:
        tuple or None: A tuple containing the user's row data, or None if not found.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        result = cursor.fetchone()
        return result
    finally:
        db.close()

def insert_user(email, username, password):
    """
    Inserts a new user into the 'users' table.
    Args:
        email (str): The user's email address.
        username (str): The user's username.
        password (str): The user's password.
    Returns:
        None
    """
    db = get_db_connection()
    try:
        hashed_pw = hash_password(password)
        cursor = db.cursor()
        cursor.execute("INSERT INTO users (email, username, password) VALUES (?, ?, ?)", (email, username, hashed_pw))
        db.commit()
    finally:
        db.close()

def get_token(email):
    """
    Retrieves the authentication token for a user based on their email.
    Args:
        email (str): The user's email address.
    Returns:
        str or None: The authentication token if found, otherwise None.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT token FROM logged_in_users WHERE email = ?", (email,))
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        db.close()

def insert_token(email, token):
    """
    Inserts a new authentication token for a user into the 'logged_in_users' table.
    Args:
        email (str): The user's email address.
        token (str): The authentication token.
    Returns:
        None
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("INSERT INTO logged_in_users (email, token) VALUES (?, ?)", (email, token))
        db.commit()
    finally:
        db.close()

def validate_login(email, password):
    """
    Validates a user's login credentials by checking the email and password.
    Args:
        email (str): The user's email address.
        password (str): The user's password.
    Returns:
        bool: True if the credentials are valid, False otherwise.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT password FROM users WHERE email = ?", (email,))
        result = cursor.fetchone()
        if not result:
            return False
        stored_hash = result[0]
        return check_password(password, stored_hash)
    finally:
        db.close()

def sign_out_user(token):
    """
    Signs out a user by deleting their authentication token from the database.
    Args:
        token (str): The authentication token.
    Returns:
        str or None: The user's email if the token was found and deleted, otherwise None.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
        result = cursor.fetchone()
        if not result:
            return None
        email = result[0]
        cursor.execute("DELETE FROM logged_in_users WHERE token = ?", (token,))
        db.commit()
        return email
    finally:
        db.close()

def get_email_by_token(token):
    """
    Retrieves the email associated with a given authentication token.
    Args:
        token (str): The authentication token.
    Returns:
        str or None: The user's email if the token is found, otherwise None.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        db.close()

def get_user_info(email):
    """
    Retrieves the email and username of a user based on their email address.
    Args:
        email (str): The user's email address.
    Returns:
        tuple or None: A tuple containing the user's email and username, or None if not found.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT email, username FROM users WHERE email = ?", (email,))
        result = cursor.fetchone()
        return result if result else None
    finally:
        db.close()

def update_username_db(email, new_username):
    """
    Updates a user's username in the database.
    Args:
        email (str): The user's email address.
        new_username (str): The new username to set.
    Returns:
        None
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("UPDATE users SET username = ? WHERE email = ?", (new_username, email))
        db.commit()
    finally:
        db.close()

def update_password_db(email, new_password):
    """
    Updates a user's password in the database.
    Args:
        email (str): The user's email address.
        new_password (str): The new password to set.
    Returns:
        None
    """
    hashed_password = hash_password(new_password)
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("UPDATE users SET password = ? WHERE email = ?", (hashed_password, email))
        db.commit()
    finally:
        db.close()

def get_user_password(email):
    """
    Retrieves the hashed password of a user based on their email address.
    Args:
        email (str): The user's email address.
    Returns:
        str or None: The hashed password if found, otherwise None.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT password FROM users WHERE email = ?", (email,))
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        db.close()
