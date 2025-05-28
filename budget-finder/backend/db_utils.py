import sqlite3
import random
import string
from datetime import datetime, timezone # Import datetime for timestamping
import json
import bcrypt

DATABASE = 'database.db'

def init_db():
    """
    Initializes the database by creating tables if they do not exist.
    """
    with sqlite3.connect(DATABASE) as db:
        with open('schema.sql', 'r') as f:
            db.executescript(f.read())

def hash_password(password: str) -> str:
    """
    Hashes a password using bcrypt.
    Args:
        password (str): The password to hash.
    Returns:
        str: The hashed password.
    """
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    return hashed.decode('utf-8')

def check_password(password: str, hashed_password: str) -> bool:
    """
    Checks if the provided password matches the hashed password.
    Args:
        password (str): The plain-text password to check.
        hashed_password (str): The hashed password to compare against.
    Returns:
        bool: True if the password matches, False otherwise.
    """
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def generate_token(length=36):
    """
    Generates a random alphanumeric token of specified length.
    Args:
        length (int): The length of the token to generate.
    Returns:
        str: The generated token.
    """
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def get_user_by_email(email):
    """
    Retrieves a user record from the 'users' table based on the provided email.
    Args:
        email (str): The user's email address.
    Returns:
        tuple or None: A tuple containing the user's row data, or None if not found.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        return cursor.fetchone()

def get_user_by_username(username):
    """
    Retrieves a user record from the 'users' table based on the provided username.
    Args:
        username (str): The user's username.
    Returns:
        tuple or None: A tuple containing the user's row data, or None if not found.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        return cursor.fetchone()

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
    with sqlite3.connect(DATABASE) as db:
        hashed_pw = hash_password(password)
        cursor = db.cursor()
        cursor.execute("INSERT INTO users (email, username, password) VALUES (?, ?, ?)", (email, username, hashed_pw))
        db.commit()

def get_token(email):
    """
    Retrieves the authentication token for a user based on their email.
    Args:
        email (str): The user's email address.
    Returns:
        str or None: The authentication token if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT token FROM logged_in_users WHERE email = ?", (email,))
        result = cursor.fetchone()
        return result[0] if result else None

def insert_token(email, token):
    """
    Inserts a new authentication token for a user into the 'logged_in_users' table.
    Args:
        email (str): The user's email address.
        token (str): The authentication token.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("INSERT INTO logged_in_users (email, token) VALUES (?, ?)", (email, token))
        db.commit()

def validate_login(email, password):
    """
    Validates a user's login credentials by checking the email and password.
    Args:
        email (str): The user's email address.
        password (str): The user's password.
    Returns:
        bool: True if the credentials are valid, False otherwise.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        result = cursor.execute("SELECT password FROM users WHERE email = ?", (email,)).fetchone()
        if not result:
            return False
        stored_hash = result[0]
        return check_password(password, stored_hash)

def sign_out_user(token):
    """
    Signs out a user by deleting their authentication token from the database.
    Args:
        token (str): The authentication token.
    Returns:
        str or None: The user's email if the token was found and deleted, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
        result = cursor.fetchone()
        if not result:
            return None
        email = result[0]
        cursor.execute("DELETE FROM logged_in_users WHERE token = ?", (token,))
        db.commit()
        return email

def get_email_by_token(token):
    """
    Retrieves the email associated with a given authentication token.
    Args:
        token (str): The authentication token.
    Returns:
        str or None: The user's email if the token is found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
        result = cursor.fetchone()
        return result[0] if result else None

def get_user_info(email):
    """
    Retrieves the email and username of a user based on their email address.
    Args:
        email (str): The user's email address.
    Returns:
        tuple or None: A tuple containing the user's email and username, or None if not found.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT email, username FROM users WHERE email = ?", (email,))
        return cursor.fetchone()
    
def update_username_db(email, new_username):
    """
    Updates a user's username in the database.
    Args:
        email (str): The user's email address.
        new_username (str): The new username to set.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("UPDATE users SET username = ? WHERE email = ?", (new_username, email))
        db.commit()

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
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("UPDATE users SET password = ? WHERE email = ?", (hashed_password, email))
        db.commit()

def get_user_password(email):
    """
    Retrieves the hashed password of a user based on their email address.
    Args:
        email (str): The user's email address.
    Returns:
        str or None: The hashed password if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT password FROM users WHERE email = ?", (email,))
        result = cursor.fetchone()
        return result[0] if result else None

def create_budget(email, budget_name):
    """
    Creates a new budget for a user and initializes its first element.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget to create.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("INSERT INTO budgets (user_email, name) VALUES (?, ?)", (email, budget_name))
        cursor.execute("""
            INSERT INTO budget_elements (user_email, budget_name, name, path, parent_path, amount)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (email, budget_name, budget_name, budget_name, None, 0))
        db.commit()

def get_user_budgets(email):
    """
    Retrieves all budgets associated with a user's email address.
    Args:
        email (str): The user's email address.
    Returns:
        list of str: A list of budget names associated with the user.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT name FROM budgets WHERE user_email = ?", (email,))
        return [row[0] for row in cursor.fetchall()]

def delete_budget_and_elements(email, budget_name):
    """
    Deletes a budget and all its associated elements from the database.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget to delete.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("DELETE FROM income_sources WHERE user_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budget_elements WHERE user_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budget_keywords WHERE user_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budget_viewers WHERE owner_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budget_editors WHERE owner_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
        db.commit()

def insert_budget_element(email, budget_name, element_name, amount, path, parent_path):
    """
    Inserts a new budget element into the database.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        element_name (str): The name of the new budget element.
        amount (float): The amount for the new budget element.
        path (str): The full path of the new budget element.
        parent_path (str): The path of the parent budget element.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO budget_elements (user_email, budget_name, name, amount, path, parent_path)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (email, budget_name, element_name, amount, path, parent_path))
        db.commit()

def budget_exists(email, budget_name):
    """
    Checks if a budget exists for a given user.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
    Returns:
        bool: True if the budget exists, False otherwise.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
        return cursor.fetchone() is not None

def get_budget_elements_by_path(requester_email, owner_email, budget_name, parent_path):
    """
    Retrieves all budget elements under a given path for a specific budget.
    Args:
        requester_email (str): The email of the user requesting the data.
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        parent_path (str or None): The parent path in the budget hierarchy for which to retrieve
                                   child elements. Use None to fetch top-level elements.
    Returns:
        list of tuples: Each tuple represents a budget element with fields:
            - name (str): Name of the budget element.
            - amount (float): Amount allocated for the element.
            - path (str): Full path identifier of the element.
            - parent_path (str or None): Path of the parent element.
            - status (str): Visibility status ('public' or 'private') of the element
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()

        # Get budget status
        cursor.execute("SELECT status FROM budgets WHERE user_email = ? AND name = ?", (owner_email, budget_name))
        row = cursor.fetchone()
        if not row:
            return []

        budget_status = row[0]

        # If requester is the owner
        if requester_email == owner_email:
            access_granted = True
        else:
            # Check if requester is a viewer
            cursor.execute("""
                SELECT 1 FROM budget_viewers
                WHERE budget_name = ? AND owner_email = ? AND viewer_email = ?
            """, (budget_name, owner_email, requester_email))
            is_viewer = cursor.fetchone() is not None

            # Check if requester is an editor
            cursor.execute("""
                SELECT 1 FROM budget_editors
                WHERE budget_name = ? AND owner_email = ? AND editor_email = ?
            """, (budget_name, owner_email, requester_email))
            is_editor = cursor.fetchone() is not None

            # Grant access if public or if invited
            access_granted = budget_status == 'public' or is_viewer or is_editor

        if not access_granted:
            return []

        # Fetch all children regardless of their status (visibility will be handled in frontend)
        cursor.execute("""
            SELECT name, amount, path, parent_path, status FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND parent_path = ?
        """, (owner_email, budget_name, parent_path))

        return cursor.fetchall()

def delete_budget_element_recursive(email, budget_name, path):
    """
    Recursively deletes a budget element and all its children from the database.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        path (str): The path of the budget element to delete.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()

        def delete_children(p):
            cursor.execute("""
                SELECT path FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND parent_path = ?
            """, (email, budget_name, p))
            children = cursor.fetchall()
            for (child_path,) in children:
                delete_children(child_path)
                cursor.execute("""
                    DELETE FROM budget_elements
                    WHERE user_email = ? AND budget_name = ? AND path = ?
                """, (email, budget_name, child_path))

        delete_children(path)
        cursor.execute("""
            DELETE FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (email, budget_name, path))
        db.commit()

def update_budget_element_amount_db(email, budget_name, path, new_amount):
    """
    Updates the amount of a specific budget element by path.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        path (str): The full path of the budget element.
        new_amount (float): The new amount to set for the budget element.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            UPDATE budget_elements SET amount = ?
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (new_amount, email, budget_name, path))
        db.commit()

def get_budget_element_amount(requester_email, owner_email, budget_name, path):
    """
    Retrieves the amount of a specific budget element by path.
    Args:
        requester_email (str): The email of the user requesting the data.
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        path (str): The full path of the budget element.
    Returns:
        float or None: The amount of the budget element if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()

        cursor.execute("SELECT status FROM budgets WHERE user_email = ? AND name = ?", (owner_email, budget_name))
        row = cursor.fetchone()
        if not row:
            return None
        budget_status = row[0]

        if requester_email == owner_email:
            has_access = True
        else:
            cursor.execute("""
                SELECT 1 FROM budget_viewers
                WHERE budget_name = ? AND owner_email = ? AND viewer_email = ?
            """, (budget_name, owner_email, requester_email))
            is_viewer = cursor.fetchone() is not None

            cursor.execute("""
                SELECT 1 FROM budget_editors
                WHERE budget_name = ? AND owner_email = ? AND editor_email = ?
            """, (budget_name, owner_email, requester_email))
            is_editor = cursor.fetchone() is not None

            has_access = is_viewer or is_editor

            if not has_access and budget_status == 'public':
                cursor.execute("""
                    SELECT amount FROM budget_elements
                    WHERE user_email = ? AND budget_name = ? AND path = ? AND status = 'public'
                """, (owner_email, budget_name, path))
                result = cursor.fetchone()
                return result[0] if result else None

        if has_access:
            cursor.execute("""
                SELECT amount FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND path = ?
            """, (owner_email, budget_name, path))
            result = cursor.fetchone()
            return result[0] if result else None

        return None

def replace_keywords(email, budget_name, new_keywords):
    """
    Replaces the keywords for a given budget with new ones.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        new_keywords (list of str): List of new keywords to set for the budget.
    Returns:
        None
    Raises:
        ValueError: If the number of keywords exceeds 10.
    """
    if len(new_keywords) > 10:
        raise ValueError("Maximum of 10 keywords allowed.")
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM budget_keywords
            WHERE user_email = ? AND budget_name = ?
        """, (email, budget_name))
        for keyword in new_keywords:
            if keyword.strip():
                cursor.execute("""
                    INSERT INTO budget_keywords (user_email, budget_name, keyword)
                    VALUES (?, ?, ?)
                """, (email, budget_name, keyword.strip()))
        db.commit()

def get_keywords(requester_email, owner_email, budget_name):
    """
    Retrieves the keywords associated with a budget, considering visibility rules.
    Args:
        requester_email (str): The email of the user requesting the data.
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
    Returns:
        list of str: A list of keywords associated with the budget, or an empty list 
                     if access is denied.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()

        # Fetch budget status
        cursor.execute("SELECT status FROM budgets WHERE user_email = ? AND name = ?", (owner_email, budget_name))
        row = cursor.fetchone()
        if not row:
            return []

        budget_status = row[0]

        # If requester is the owner
        if requester_email == owner_email:
            access_granted = True
        else:
            # Check if requester is a viewer
            cursor.execute("""
                SELECT 1 FROM budget_viewers
                WHERE budget_name = ? AND owner_email = ? AND viewer_email = ?
            """, (budget_name, owner_email, requester_email))
            is_viewer = cursor.fetchone() is not None

            # Check if requester is an editor
            cursor.execute("""
                SELECT 1 FROM budget_editors
                WHERE budget_name = ? AND owner_email = ? AND editor_email = ?
            """, (budget_name, owner_email, requester_email))
            is_editor = cursor.fetchone() is not None

            # Grant access if public or invited
            access_granted = budget_status == 'public' or is_viewer or is_editor

        if not access_granted:
            return []

        # Fetch and return keywords
        cursor.execute("""
            SELECT keyword FROM budget_keywords
            WHERE user_email = ? AND budget_name = ?
        """, (owner_email, budget_name))
        return [row[0] for row in cursor.fetchall()]

def update_budget_status(email, budget_name, status):
    """
    Updates the visibility status (public/private) of a budget.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        status (str): The new status ('public' or 'private') to set.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            UPDATE budgets SET status = ?
            WHERE user_email = ? AND name = ?
        """, (status, email, budget_name))
        db.commit()

def get_budget_status(email, budget_name):
    """
    Retrieves the visibility status of a budget.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
    Returns:
        str or None: The status ('public' or 'private') if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT status FROM budgets WHERE user_email = ? AND name = ?
        """, (email, budget_name))
        result = cursor.fetchone()
        return result[0] if result else None

def get_budget_element_status(email, budget_name, path):
    """
    Retrieves the visibility status of a specific budget element.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        path (str): The full path of the budget element.
    Returns:
        str or None: The status ('public' or 'private') if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT status FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (email, budget_name, path))
        result = cursor.fetchone()
        return result[0] if result else None

def update_budget_element_status(email, budget_name, path, status):
    """
    Updates the visibility status of a specific budget element.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        path (str): The full path of the budget element.
        status (str): The new status ('public' or 'private') to set.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            UPDATE budget_elements
            SET status = ?
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (status, email, budget_name, path))
        db.commit()

def get_element_parent_and_status(email, budget_name, path):
    """
    Retrieves the parent path and status of a specific budget element.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        path (str): The full path of the budget element.
    Returns:
        tuple: (parent_path, parent_status) if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        # Get parent_path of the current element
        cursor.execute("""
            SELECT parent_path FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (email, budget_name, path))
        result = cursor.fetchone()
        if not result:
            return None
        parent_path = result[0]

        if not parent_path:
            return None

        # Now fetch the status of that parent
        cursor.execute("""
            SELECT status FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (email, budget_name, parent_path))
        result = cursor.fetchone()
        if not result:
            return None

        parent_status = result[0]
        return parent_path, parent_status

def set_all_children_private(email, budget_name, parent_path, cursor=None):
    """
    Recursively sets all child elements of a given parent path to 'private'.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        parent_path (str): The path of the parent element.
        cursor (sqlite3.Cursor, optional): An existing database cursor. If None, 
                                           a new connection is created.
    Returns:
        None
    """
    close_db = False

    if cursor is None:
        db = sqlite3.connect(DATABASE)
        cursor = db.cursor()
        close_db = True

    cursor.execute("""
        SELECT path FROM budget_elements
        WHERE user_email = ? AND budget_name = ? AND parent_path = ?
    """, (email, budget_name, parent_path))
    children = cursor.fetchall()

    for (child_path,) in children:
        cursor.execute("""
            UPDATE budget_elements
            SET status = 'private'
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (email, budget_name, child_path))
        set_all_children_private(email, budget_name, child_path, cursor)

    if close_db:
        db.commit()
        db.close()

def add_income_source(email, budget_name, element_path, source_name, amount):
    """
    Adds a new income source to a specific budget element by path.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        element_path (str): The path of the budget element.
        source_name (str): The name of the income source.
        amount (float): The amount associated with the income source.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO income_sources (user_email, budget_name, element_path, source_name, amount)
            VALUES (?, ?, ?, ?, ?)
        """, (email, budget_name, element_path, source_name, amount))
        db.commit()

def get_income_sources(requester_email, owner_email, budget_name, element_path):
    """
    Retrieves all income sources for a specific budget element by path.
    Args:
        requester_email (str): The email of the user requesting the data.
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        element_path (str): The path of the budget element.
    Returns:
        list of tuples: Each tuple contains (source_name, amount) for the income sources.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()

        # Get budget status
        cursor.execute("SELECT status FROM budgets WHERE user_email = ? AND name = ?", (owner_email, budget_name))
        row = cursor.fetchone()
        if not row:
            return []
        budget_status = row[0]

        # Allow if owner
        if requester_email == owner_email:
            pass
        else:
            # Check if requester is invited as viewer
            cursor.execute("""
                SELECT 1 FROM budget_viewers
                WHERE budget_name = ? AND owner_email = ? AND viewer_email = ?
            """, (budget_name, owner_email, requester_email))
            is_viewer = cursor.fetchone() is not None

            # Check if requester is invited as editor
            cursor.execute("""
                SELECT 1 FROM budget_editors
                WHERE budget_name = ? AND owner_email = ? AND editor_email = ?
            """, (budget_name, owner_email, requester_email))
            is_editor = cursor.fetchone() is not None

            # If not public and not invited, deny access
            if budget_status != 'public' and not is_viewer and not is_editor:
                return []

            # If budget is public or user is invited, check element visibility
            cursor.execute("""
                SELECT status FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND path = ?
            """, (owner_email, budget_name, element_path))
            element = cursor.fetchone()

            # If no element or element is private and user isn't invited, deny access
            if not element:
                return []

            element_status = element[0]
            if element_status != 'public' and not is_viewer and not is_editor:
                return []

        # Access granted, fetch income sources
        cursor.execute("""
            SELECT source_name, amount FROM income_sources
            WHERE user_email = ? AND budget_name = ? AND element_path = ?
        """, (owner_email, budget_name, element_path))
        return cursor.fetchall()


def delete_income_source(email, budget_name, element_path, source_name):
    """
    Deletes a specific income source from a budget element.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        element_path (str): The path of the budget element.
        source_name (str): The name of the income source to delete.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM income_sources
            WHERE user_email = ? AND budget_name = ? AND element_path = ? AND source_name = ?
        """, (email, budget_name, element_path, source_name))
        db.commit()

def search_public_budgets_by_keywords(keywords):
    """
    Searches for public budgets that match any of the provided keywords.
    Args:
        keywords (list of str): List of keywords to search for.
    Returns:
        list of dict: Each dictionary contains 'name' and 'owner_email' of the matching budgets.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        placeholders = ','.join('?' for _ in keywords)
        cursor.execute(f"""
            SELECT DISTINCT b.name, b.user_email, b.last_updated
            FROM budgets b
            JOIN budget_keywords k ON b.user_email = k.user_email AND b.name = k.budget_name
            WHERE b.status = 'public' AND k.keyword IN ({placeholders})
        """, keywords)
        return [{'name': row[0], 'owner_email': row[1], 'last_updated': row[2]} for row in cursor.fetchall()]

def get_owner_of_public_budget(budget_name):
    """
    Retrieves the owner of a public budget by its name.
    Args:
        budget_name (str): The name of the budget.
    Returns:
        str or None: The email of the budget owner if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT user_email FROM budgets
            WHERE name = ? AND status = 'public'
        """, (budget_name,))
        result = cursor.fetchone()
        return result[0] if result else None

def get_all_budget_elements_for_public_display(owner_email, budget_name, parent_path):
    """
    Retrieves all budget elements for a public budget, including their income sources.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        parent_path (str or None): The parent path in the budget hierarchy for which to retrieve
                                   child elements. Use None to fetch top-level elements.
    Returns:
        list of tuples: Each tuple represents a budget element with fields:
            - name (str): Name of the budget element.
            - amount (float): Amount allocated for the element.
            - path (str): Full path identifier of the element.
            - parent_path (str or None): Path of the parent element.
            - status (str): Visibility status ('public' or 'private') of the element
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT name, amount, path, parent_path, status FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND parent_path = ?
        """, (owner_email, budget_name, parent_path))
        return cursor.fetchall()

def get_public_budget_owner_username(budget_name, owner_email):
    """
    Retrieves the username of the owner of a public budget.
    Args:
        budget_name (str): The name of the budget.
        owner_email (str): The email of the budget owner.
    Returns:
        str or None: The username of the budget owner if the budget is public, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT status FROM budgets
            WHERE name = ? AND user_email = ?
        """, (budget_name, owner_email))
        row = cursor.fetchone()
        if not row or row[0] != 'public':
            return None

        cursor.execute("""
            SELECT username FROM users
            WHERE email = ?
        """, (owner_email,))
        user_row = cursor.fetchone()
        return user_row[0] if user_row else None

def update_budget_last_updated(email, budget_name):
    """
    Updates the last_updated timestamp of a budget.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
    Returns:
        bool: True if the update was successful, False if the budget does not exist.
    """
    current_time = datetime.now(timezone.utc).isoformat(timespec='seconds')
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT 1 FROM budgets
            WHERE user_email = ? AND name = ?
        """, (email, budget_name))
        if cursor.fetchone() is None:
            return False

        cursor.execute("""
            UPDATE budgets
            SET last_updated = ?
            WHERE user_email = ? AND name = ?
        """, (current_time, email, budget_name))
        db.commit()
        return True

def get_budget_last_updated(requester_email, owner_email, budget_name):
    """
    Retrieves the last updated timestamp of a budget, considering visibility rules and invited access.
    Args:
        requester_email (str): The email of the user requesting the data.
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
    Returns:
        tuple: (bool, str, str or None)
            - bool: True if access is granted, False otherwise.
            - str: Message indicating the result of the access check.
            - str or None: The last updated timestamp if access is granted, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT last_updated, status FROM budgets
            WHERE user_email = ? AND name = ?
        """, (owner_email, budget_name))
        row = cursor.fetchone()

        if not row:
            return False, "Budget not found", None

        last_modified, status = row

        # Owner always has access
        if requester_email == owner_email:
            return True, "Access granted: owner", last_modified

        # Public budget
        if status == 'public':
            return True, "Access granted: public", last_modified

        # Check if the requester is a viewer
        cursor.execute("""
            SELECT 1 FROM budget_viewers
            WHERE budget_name = ? AND owner_email = ? AND viewer_email = ?
        """, (budget_name, owner_email, requester_email))
        is_viewer = cursor.fetchone() is not None

        # Check if the requester is an editor
        cursor.execute("""
            SELECT 1 FROM budget_editors
            WHERE budget_name = ? AND owner_email = ? AND editor_email = ?
        """, (budget_name, owner_email, requester_email))
        is_editor = cursor.fetchone() is not None

        if is_viewer or is_editor:
            return True, "Access granted: invited viewer or editor", last_modified

        return False, "Access denied: private budget", None

def add_budget_review(owner_email, budget_name, reviewer_email, rating, text):
    """
    Adds or updates a review for a budget.
    Args:
        owner_email (str): Owner of the budget being reviewed.
        budget_name (str): Name of the budget.
        reviewer_email (str): The email of the reviewer.
        rating (int): Rating given by the reviewer.
        text (str): Review text.
    Returns:
        None
    """
    timestamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO budget_reviews (owner_email, budget_name, reviewer_email, timestamp, rating, text)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(owner_email, budget_name, reviewer_email)
            DO UPDATE SET timestamp = excluded.timestamp, rating = excluded.rating, text = excluded.text
        """, (owner_email, budget_name, reviewer_email, timestamp, rating, text))
        db.commit()

def delete_budget_review(owner_email, budget_name, requester_email):
    """
    Deletes a review for a budget.
    Args:
        owner_email (str): Owner of the budget being reviewed.
        budget_name (str): Name of the budget.
        requester_email (str): The email of the user requesting the deletion.
    Returns:
        bool: True if the review was deleted, False if it didn't exist.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM budget_reviews
            WHERE owner_email = ? AND budget_name = ? AND reviewer_email = ?
        """, (owner_email, budget_name, requester_email))
        db.commit()
        return cursor.rowcount > 0

def get_budget_reviews(owner_email, budget_name):
    """
    Retrieves all reviews for a budget.
    Args:
        owner_email (str): Owner of the budget being reviewed.
        budget_name (str): Name of the budget.
    Returns:
        list of dict: Each dictionary contains review data including reviewer email, timestamp, rating, and text.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT reviewer_email, timestamp, rating, text
            FROM budget_reviews
            WHERE owner_email = ? AND budget_name = ?
            ORDER BY timestamp DESC
        """, (owner_email, budget_name))
        rows = cursor.fetchall()
        return [
            {
                'reviewer': get_user_by_email(row[0])[1],
                'timestamp': row[1],
                'rating': row[2],
                'text': row[3],
            }
            for row in rows
        ]

def get_specific_budget_review(owner_email, budget_name, reviewer_email):
    """
    Retrieves a specific review for a budget.
    Args:
        owner_email (str): Owner of the budget being reviewed.
        budget_name (str): Name of the budget.
        reviewer_email (str): The email of the reviewer.
    Returns:
        dict or None: A dictionary containing review data including reviewer email, timestamp, rating, and text,
                      or None if the review doesn't exist.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT reviewer_email, timestamp, rating, text
            FROM budget_reviews
            WHERE owner_email = ? AND budget_name = ? AND reviewer_email = ?
        """, (owner_email, budget_name, reviewer_email))
        row = cursor.fetchone()
        if row:
            return {
                'reviewer_email': row[0],
                'timestamp': row[1],
                'rating': row[2],
                'text': row[3],
            }
        return None

def get_average_rating_for_budget(owner_email, budget_name):
    """
    Retrieves the average rating for a budget.
    Args:
        owner_email (str): Owner of the budget being reviewed.
        budget_name (str): Name of the budget.
    Returns:
        float: The average rating for the budget, or 0 if no reviews exist.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT AVG(rating)
            FROM budget_reviews
            WHERE owner_email = ? AND budget_name = ?
        """, (owner_email, budget_name))
        result = cursor.fetchone()
        return result[0] if result and result[0] is not None else 0

def get_root_public_element_and_income(owner_email, budget_name):
    """
    Retrieves the root public budget element and its income sources.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
    Returns:
        tuple: (list of tuples, list of dicts)
            - list of tuples: Each tuple represents a budget element with fields:
                - name (str): Name of the budget element.
                - amount (float): Amount allocated for the element.
                - path (str): Full path identifier of the element.
                - parent_path (str or None): Path of the parent element.
                - status (str): Visibility status ('public' or 'private') of the element
            - list of dicts: Each dictionary contains income source data including path, source name, and amount.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT name, amount, path, parent_path, status
            FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND path = ? AND status = 'public'
        """, (owner_email, budget_name, budget_name))
        row = cursor.fetchone()

    elements = []
    income_sources = []

    if row:
        name, amount, path, parent_path, status = row
        elements.append((name, amount, path, parent_path, status))
        sources = get_income_sources(None, owner_email, budget_name, path)
        for source_name, source_amount in sources:
            income_sources.append({
                'path': path,
                'source_name': source_name,
                'amount': source_amount
            })

    return elements, income_sources


def collect_public_elements_and_income(owner_email, budget_name, path):
    """
    Recursively collects all public budget elements and their income sources under a given path.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        path (str): The path of the budget element to start from.
    Returns:
        tuple: (list of tuples, list of dicts)
            - list of tuples: Each tuple represents a budget element with fields:
                - name (str): Name of the budget element.
                - amount (float): Amount allocated for the element.
                - path (str): Full path identifier of the element.
                - parent_path (str or None): Path of the parent element.
                - status (str): Visibility status ('public' or 'private') of the element
            - list of dicts: Each dictionary contains income source data including path, source name, and amount.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT name, amount, path, parent_path, status
            FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND parent_path = ? AND status = 'public'
        """, (owner_email, budget_name, path))
        rows = cursor.fetchall()

    all_elements = []
    all_income_sources = []


    for name, amount, element_path, parent_path, status in rows:
        # Add this public element
        all_elements.append((name, amount, element_path, parent_path, status))
        # Fetch its income sources
        sources = get_income_sources(None, owner_email, budget_name, element_path)
        for source_name, source_amount in sources:
            all_income_sources.append({
                'path': element_path,
                'source_name': source_name,
                'amount': source_amount
            })

        # Recurse into children
        sub_elements, sub_incomes = collect_public_elements_and_income(owner_email, budget_name, element_path)
        all_elements.extend(sub_elements)
        all_income_sources.extend(sub_incomes)

    return all_elements, all_income_sources

def generate_public_budget_snapshot(owner_email, budget_name):
    """
    Generates a snapshot of a public budget, including its elements and income sources.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
    Returns:
        dict: A dictionary containing the budget name, amount, keywords, elements, and income sources.
    """
    amount = get_budget_element_amount(None, owner_email, budget_name, budget_name)
    keywords = get_keywords(None, owner_email, budget_name)

    # Get public elements and incomes for top level
    root_elements, root_income_sources = get_root_public_element_and_income(owner_email, budget_name)
    # Collect nested public elements and income for all children
    children_elements, children_income_sources = collect_public_elements_and_income(owner_email, budget_name, budget_name) 

    elements = root_elements + children_elements
    income_sources = root_income_sources + children_income_sources
    print(elements)
    return {
        'budget_name': budget_name,
        'amount': amount,
        'keywords': keywords,
        'elements': [
            {
                'name': e[0],
                'amount': e[1],
                'path': e[2],
                'parent_path': e[3],
                'status': e[4]
            } for e in elements
        ],
        'income_sources': income_sources
    }

def save_public_budget_snapshot(user_email, budget_name, owner_email, snapshot):
    """
    Saves a snapshot of a public budget for a specific user.
    Args:
        user_email (str): The email of the user saving the snapshot.
        budget_name (str): The name of the budget.
        owner_email (str): The email of the budget owner.
        snapshot (dict): The budget snapshot to save.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO saved_budgets
            (user_email, original_budget_name, original_owner_email, snapshot_json, saved_name)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_email,
            budget_name,
            owner_email,
            json.dumps(snapshot),
            budget_name  # saved_name = same as original by default
        ))
        db.commit()

def get_all_saved_budgets_for_user(user_email):
    """
    Retrieves all saved budgets for a specific user.
    Args:
        user_email (str): The email of the user.
    Returns:
        list of dict: Each dictionary contains saved budget data including original owner email,
                        original budget name, saved name, and saved timestamp.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT original_owner_email, original_budget_name, saved_name, saved_at
            FROM saved_budgets
            WHERE user_email = ?
            ORDER BY saved_at DESC
        """, (user_email,))
        rows = cursor.fetchall()
        return [
            {
                'original_owner_email': row[0],
                'original_budget_name': row[1],
                'saved_name': row[2],
                'saved_at': row[3]
            }
            for row in rows
        ]

def get_specific_saved_budget(user_email, original_owner_email, original_budget_name):
    """
    Retrieves a specific saved budget snapshot.
    Args:
        user_email (str): The email of the user.
        original_owner_email (str): The email of the original budget owner.
        original_budget_name (str): The name of the original budget.
    Returns:
        dict or None: The saved budget snapshot if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT snapshot_json
            FROM saved_budgets
            WHERE user_email = ? AND original_owner_email = ? AND original_budget_name = ?
        """, (user_email, original_owner_email, original_budget_name))
        row = cursor.fetchone()
        return json.loads(row[0]) if row else None

def delete_saved_budget(user_email, original_owner_email, original_budget_name):
    """
    Deletes a specific saved budget snapshot.
    Args:
        user_email (str): The email of the user.
        original_owner_email (str): The email of the original budget owner.
        original_budget_name (str): The name of the original budget.
    Returns:
        bool: True if the deletion was successful, False if the budget didn't exist.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM saved_budgets
            WHERE user_email = ? AND original_owner_email = ? AND original_budget_name = ?
        """, (user_email, original_owner_email, original_budget_name))
        db.commit()
        return cursor.rowcount > 0


# Viewers and editors management

def add_viewer(owner_email, budget_name, viewer_email):
    """
    Adds a viewer to a budget, preventing them from being added if they are already an editor.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        viewer_email (str): The email of the viewer to be added.
    Raises:
        ValueError: If the viewer is already an editor for the budget.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        # Prevent viewer from being added if they are already an editor
        cursor.execute("""
            SELECT 1 FROM budget_editors
            WHERE owner_email = ? AND budget_name = ? AND editor_email = ?
        """, (owner_email, budget_name, viewer_email))
        if cursor.fetchone():
            raise ValueError("User is already an editor for this budget")

        cursor.execute("""
            INSERT OR IGNORE INTO budget_viewers (owner_email, budget_name, viewer_email)
            VALUES (?, ?, ?)
        """, (owner_email, budget_name, viewer_email))
        db.commit()

def get_budgets_for_viewer(viewer_email):
    """
    Retrieves all budgets that a viewer can access.
    Args:
        viewer_email (str): The email of the viewer.
    Returns:
        list of tuples: Each tuple contains (owner_email, budget_name) for budgets the viewer can access.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT owner_email, budget_name FROM budget_viewers
            WHERE viewer_email = ?
        """, (viewer_email,))
        return cursor.fetchall()

def get_viewers_for_budget(owner_email, budget_name):
    """
    Retrieves all viewers for a specific budget.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
    Returns:
        list of str: A list of viewer emails who can view the budget.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT viewer_email FROM budget_viewers
            WHERE owner_email = ? AND budget_name = ?
        """, (owner_email, budget_name))
        return [row[0] for row in cursor.fetchall()]

def delete_viewer(owner_email, budget_name, viewer_email):
    """
    Deletes a viewer from a budget.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        viewer_email (str): The email of the viewer to be deleted.
    Returns:
        None
    """
    print("Owner: ", owner_email)
    print("Budget: ", budget_name)
    print("Viewer: ", viewer_email)
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM budget_viewers
            WHERE owner_email = ? AND budget_name = ? AND viewer_email = ?
        """, (owner_email, budget_name, viewer_email))
        db.commit()
        rows_deleted = cursor.rowcount
        return rows_deleted > 0

def add_editor(owner_email, budget_name, editor_email):
    """
    Adds an editor to a budget, preventing them from being added if they are already a viewer.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        editor_email (str): The email of the editor to be added.
    Raises:
        ValueError: If the editor is already a viewer for the budget.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        # Prevent editor if already a viewer
        cursor.execute("""
            SELECT 1 FROM budget_viewers
            WHERE owner_email = ? AND budget_name = ? AND viewer_email = ?
        """, (owner_email, budget_name, editor_email))
        if cursor.fetchone():
            raise ValueError("User is already a viewer for this budget")

        cursor.execute("""
            INSERT OR IGNORE INTO budget_editors (owner_email, budget_name, editor_email)
            VALUES (?, ?, ?)
        """, (owner_email, budget_name, editor_email))
        db.commit()

def get_budgets_for_editor(editor_email):
    """
    Retrieves all budgets that an editor can access.
    Args:
        editor_email (str): The email of the editor.
    Returns:
        list of tuples: Each tuple contains (owner_email, budget_name) for budgets the editor can access.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT owner_email, budget_name FROM budget_editors
            WHERE editor_email = ?
        """, (editor_email,))
        return cursor.fetchall()

def get_editors_for_budget(owner_email, budget_name):
    """
    Retrieves all editors for a specific budget.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
    Returns:
        list of str: A list of editor emails who can edit the budget.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT editor_email FROM budget_editors
            WHERE owner_email = ? AND budget_name = ?
        """, (owner_email, budget_name))
        return [row[0] for row in cursor.fetchall()]

def delete_editor(owner_email, budget_name, editor_email):
    """
    Deletes an editor from a budget.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        editor_email (str): The email of the editor to be deleted.
    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM budget_editors
            WHERE owner_email = ? AND budget_name = ? AND editor_email = ?
        """, (owner_email, budget_name, editor_email))
        db.commit()
        rows_deleted = cursor.rowcount
        return rows_deleted > 0

def is_editor(owner_email, budget_name, requester_email):
    """
    Checks if a user is an editor for a specific budget.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        requester_email (str): The email of the user requesting the check.
    Returns:
        bool: True if the user is an editor, False otherwise.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT 1 FROM budget_editors
            WHERE owner_email = ? AND budget_name = ? AND editor_email = ?
        """, (owner_email, budget_name, requester_email))
        return cursor.fetchone() is not None