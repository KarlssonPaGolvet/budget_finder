import sqlite3
import random
import string
from datetime import datetime, timezone # Import datetime for timestamping
import json
import bcrypt

DATABASE = 'database.db'

def init_db():
    """
    Initializes the SQLite database by executing the SQL schema from 'schema.sql'.
    This creates the necessary tables if they do not already exist.
    """
    with sqlite3.connect(DATABASE) as db:
        with open('schema.sql', 'r') as f:
            db.executescript(f.read())

def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    return hashed.decode('utf-8')

def check_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def generate_token(length=36):
    """
    Generates a random alphanumeric token of the specified length.

    Args:
        length (int): Length of the token. Default is 36.

    Returns:
        str: A random string of letters and digits.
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
        username (str): The user's chosen username.

    Returns:
        tuple or None: A tuple containing the user's row data, or None if not found.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        return cursor.fetchone()

def insert_user(email, username, password):
    """
    Inserts a new user into the 'users' table with the provided email, username, and password.

    Args:
        email (str): The user's email address.
        username (str): The user's chosen username.
        password (str): The user's password (should already be hashed if applicable).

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
        str or None: The user's token if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT token FROM logged_in_users WHERE email = ?", (email,))
        result = cursor.fetchone()
        return result[0] if result else None

def insert_token(email, token):
    """
    Inserts a new token into the 'logged_in_users' table for the specified email.

    Args:
        email (str): The user's email address.
        token (str): The authentication token to store.

    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("INSERT INTO logged_in_users (email, token) VALUES (?, ?)", (email, token))
        db.commit()

def validate_login(email, password):
    """
    Validates user credentials by checking if a user with the given email and password exists.

    Args:
        email (str): The user's email address.
        password (str): The user's password.

    Returns:
        bool: True if credentials are valid, False otherwise.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        result = cursor.execute("SELECT password FROM users WHERE email = ?", (email,)).fetchone()
        if not result:
            return False
        stored_hash = result[0]
        return check_password(password, stored_hash)

def delete_logged_in_user(token):
    """
    Deletes a logged-in user session based on the authentication token.

    Args:
        token (str): The user's authentication token.

    Returns:
        str or None: The email of the deleted user if found, otherwise None.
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
    Retrieves the email address associated with a given authentication token.

    Args:
        token (str): The authentication token.

    Returns:
        str or None: The user's email if found, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT email FROM logged_in_users WHERE token = ?", (token,))
        result = cursor.fetchone()
        return result[0] if result else None

def get_user_info(email):
    """
    Retrieves a user's email and username based on their email address.

    Args:
        email (str): The user's email address.

    Returns:
        tuple or None: A tuple (email, username) if the user exists, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT email, username FROM users WHERE email = ?", (email,))
        return cursor.fetchone()
    
def update_username_db(email, new_username):
    """
    Updates the username of a user identified by their email address.

    Args:
        email (str): The user's email address.
        new_username (str): The new username to be set.

    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("UPDATE users SET username = ? WHERE email = ?", (new_username, email))
        db.commit()

def update_password_db(email, new_password):
    """
    Updates a user's password in the database (hashed using bcrypt).

    Args:
        email (str): The user's email address.
        new_password (str): The new plain-text password.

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
    Retrieves the hashed password associated with a user's email.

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
    Creates a new budget and its top-level budget element for a user.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.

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
    Retrieves the list of budget names associated with a user.

    Args:
        email (str): The user's email address.

    Returns:
        list of str: A list of budget names.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT name FROM budgets WHERE user_email = ?", (email,))
        return [row[0] for row in cursor.fetchall()]

def delete_budget_and_elements(email, budget_name):
    """
    Deletes a budget and all associated budget elements for a user.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget to delete.

    Returns:
        None
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("DELETE FROM budget_elements WHERE user_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
        db.commit()

def insert_budget_element(email, budget_name, element_name, amount, path, parent_path):
    """
    Inserts a new budget element into the 'budget_elements' table.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget this element belongs to.
        element_name (str): The name of the budget element.
        amount (float): The amount assigned to this element.
        path (str): The full unique path of this element.
        parent_path (str or None): The path of the parent element, or None for top-level.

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
    Checks whether a budget exists for the specified user.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget to check.

    Returns:
        bool: True if the budget exists, False otherwise.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
        return cursor.fetchone() is not None

def get_budget_elements_by_path(requester_email, owner_email, budget_name, parent_path):
    """
    Retrieves budget elements that are direct children of a given parent path for a specific budget.

    Args:
        requester_email (str): The email of the user requesting the data (may be public viewer).
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        parent_path (str): The path of the parent budget element.

    Returns:
        list of tuples: (name, amount, path, parent_path, status) for visible child elements.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("SELECT status FROM budgets WHERE user_email = ? AND name = ?", (owner_email, budget_name))
        row = cursor.fetchone()
        if not row:
            return []
    
        budget_status = row[0]

        if budget_status == 'public':
            cursor.execute("""
                SELECT name, amount, path, parent_path, status FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND parent_path = ?
            """, (owner_email, budget_name, parent_path))
        else:
            if requester_email != owner_email:
                return []
            cursor.execute("""
                SELECT name, amount, path, parent_path, status FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND parent_path = ?
            """, (owner_email, budget_name, parent_path))

        return cursor.fetchall()

def delete_budget_element_recursive(email, budget_name, path):
    """
    Recursively deletes a budget element and all of its descendant elements from the database by path.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        path (str): The full path of the budget element to delete.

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
    Updates the amount for a specific budget element identified by its path.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        path (str): The path of the budget element to update.
        new_amount (float): The new amount to assign.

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
    Retrieves the amount assigned to a specific budget element by path.

    Args:
        requester_email (str): The email of the user requesting the data.
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        path (str): The full path of the budget element.

    Returns:
        float or None: The amount if accessible, otherwise None.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()

        cursor.execute("SELECT status FROM budgets WHERE user_email = ? AND name = ?", (owner_email, budget_name))
        row = cursor.fetchone()
        if not row:
            return None
        budget_status = row[0]

        if requester_email == owner_email:
            cursor.execute("""
                SELECT amount FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND path = ?
            """, (owner_email, budget_name, path))
        elif budget_status == 'public':
            cursor.execute("""
                SELECT amount FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND path = ? AND status = 'public'
            """, (owner_email, budget_name, path))
        else:
            return None

        result = cursor.fetchone()
        return result[0] if result else None

def replace_keywords(email, budget_name, new_keywords):
    """
    Replaces all keywords associated with a specific budget.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        new_keywords (list of str): The new list of keywords to associate.

    Raises:
        ValueError: If more than 10 keywords are provided.

    Returns:
        None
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
    Retrieves the list of keywords for a given budget.

    Args:
        requester_email (str): Email of the requester (may be different than the owner).
        owner_email (str): Email of the budget owner.
        budget_name (str): Name of the budget.

    Returns:
        list of str: List of keywords, or empty list if access denied.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()

        cursor.execute("SELECT status FROM budgets WHERE user_email = ? AND name = ?", (owner_email, budget_name))
        row = cursor.fetchone()
        if not row:
            return []
        budget_status = row[0]

        if requester_email != owner_email and budget_status != 'public':
            return []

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
        status (str): The new status ('public' or 'private').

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
    Retrieves the current visibility status of a budget.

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
    Retrieves the visibility status of a specific budget element by path.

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
    Updates the visibility status (public/private) of a specific budget element.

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
    Retrieves the parent path and the visibility status of that parent
    for a given budget element.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        path (str): The full path of the current budget element.

    Returns:
        tuple or None: A tuple (parent_path, parent_status) if the parent exists, otherwise None.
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
    Recursively sets all child elements of a given budget element to 'private' status.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        parent_path (str): The path of the parent element whose children should be updated.
        cursor (sqlite3.Cursor, optional): Existing cursor for reuse. If not provided, one will be created.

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
    Adds a new income source to the specified budget element identified by path.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
        element_path (str): The path of the budget element.
        source_name (str): The name of the income source.
        amount (float): The amount of income to add.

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
    Retrieves income sources for a given budget element.

    Args:
        requester_email (str): Email of the requester.
        owner_email (str): Email of the budget owner.
        budget_name (str): Name of the budget.
        element_path (str): Path of the budget element.

    Returns:
        list of tuples: Each tuple is (source_name, amount) or empty list if access denied.
    """
    with sqlite3.connect(DATABASE) as db:
        print("owner_email", owner_email)
        print("budget_name", budget_name)
        print("element_path", element_path)
        cursor = db.cursor()

        cursor.execute("SELECT status FROM budgets WHERE user_email = ? AND name = ?", (owner_email, budget_name))
        row = cursor.fetchone()
        if not row:
            return []
        budget_status = row[0]
        
        if requester_email != owner_email:
            if budget_status != 'public':
                return []
            cursor.execute("""
                SELECT status FROM budget_elements
                WHERE user_email = ? AND budget_name = ? AND path = ?
            """, (owner_email, budget_name, element_path))
            element = cursor.fetchone()
            if not element or element[0] != 'public':
                return []

        cursor.execute("""
            SELECT source_name, amount FROM income_sources
            WHERE user_email = ? AND budget_name = ? AND element_path = ?
        """, (owner_email, budget_name, element_path))
        return cursor.fetchall()

def delete_income_source(email, budget_name, element_path, source_name):
    """
    Deletes a specific income source from a budget element by path.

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
    Searches for public budgets that contain any of the provided keywords.

    Args:
        keywords (list of str): Keywords to match against budget keywords.

    Returns:
        list of dict: Each dict contains 'name'.
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        placeholders = ','.join('?' for _ in keywords)
        cursor.execute(f"""
            SELECT DISTINCT b.name, b.user_email
            FROM budgets b
            JOIN budget_keywords k ON b.user_email = k.user_email AND b.name = k.budget_name
            WHERE b.status = 'public' AND k.keyword IN ({placeholders})
        """, keywords)
        return [{'name': row[0], 'owner_email': row[1]} for row in cursor.fetchall()]

def get_owner_of_public_budget(budget_name):
    """
    Retrieves the email address of the owner of a public budget.

    Args:
        budget_name (str): The name of the budget.

    Returns:
        str or None: The email address of the owner if the budget exists and is public, otherwise None.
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
    Returns all child elements under a given path for a public budget,
    including both public and private ones (to be displayed as locked in UI).

    Args:
        owner_email (str): The email of the owner of the budget.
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
    Returns the owner's username of a public budget.

    Args:
        budget_name (str): The name of the budget.
        owner_email (str): The email address of the user.

    Returns:
        str or None: The owner's username if the budget is public and exists, otherwise None.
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
    Updates the 'last_modified' timestamp of a budget to the current date and time.

    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.

    Returns:
        None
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
    Retrieves the last_modified timestamp of a budget if access is allowed.

    Args:
        requester_email (str or None): The email of the user making the request (None if unauthenticated).
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.

    Returns:
        tuple:
            - success (bool): True if access is allowed and data found, False otherwise.
            - message (str): Error message if access denied or not found.
            - timestamp (str or None): The last_modified timestamp if found.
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

        if requester_email != owner_email and status != 'public':
            return False, "Access denied: private budget", None

        return True, "Access granted", last_modified

def add_budget_review(owner_email, budget_name, reviewer_email, rating, text):
    """
    Adds or replaces a review for a specific budget.

    Args:
        owner_email (str): Owner of the budget being reviewed.
        budget_name (str): Name of the budget being reviewed.
        reviewer_email (str): The user submitting the review.
        rating (int): Rating between 1 and 5.
        text (str): The review text (max 100 words, should be validated before calling).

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
    Deletes a review if the requester is the same as the reviewer.

    Args:
        owner_email (str): Owner of the budget being reviewed.
        budget_name (str): Name of the budget.
        reviewer_email (str): The original reviewer.
        requester_email (str): The user attempting the deletion.

    Returns:
        bool: True if deleted, False if not authorized.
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
    Retrieves all reviews for a given budget.

    Args:
        owner_email (str): Owner of the budget.
        budget_name (str): Name of the budget.

    Returns:
        list of dict: Each review includes reviewer, timestamp, rating, text.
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
    Retrieves a specific review for a budget by a given reviewer.

    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
        reviewer_email (str): The email of the reviewer.

    Returns:
        dict or None: Dictionary with review data if found, otherwise None.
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

def collect_public_elements_and_income(owner_email, budget_name, path):
    """
    Recursively collects all public budget elements starting from a path, including their income sources.

    Returns:
        (elements: list of tuples, income_sources: list of dicts)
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
    Constructs a full snapshot of a public budget, including all public elements and income sources.

    Returns:
        dict: Full snapshot containing amount, keywords, public elements, and their income sources.
    """
    amount = get_budget_element_amount(None, owner_email, budget_name, budget_name)
    keywords = get_keywords(None, owner_email, budget_name)

    # Collect all nested public elements and income
    elements, income_sources = collect_public_elements_and_income(owner_email, budget_name, budget_name)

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
    Retrieves all saved budget snapshots for a specific user.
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
    """
    with sqlite3.connect(DATABASE) as db:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM saved_budgets
            WHERE user_email = ? AND original_owner_email = ? AND original_budget_name = ?
        """, (user_email, original_owner_email, original_budget_name))
        db.commit()
        return cursor.rowcount > 0
