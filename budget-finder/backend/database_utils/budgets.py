"""
This module defines utility functions for budget management in a database.
It includes functions for creating budgets, retrieving user budgets, deleting budgets and their 
elements, checking if a budget exists, updating budget visibility status, and managing budget 
timestamps.
"""
from datetime import datetime, timezone
from .connection import get_db_connection

def create_budget(email, budget_name):
    """
    Creates a new budget for a user and initializes its first element.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget to create.
    Returns:
        None
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("INSERT INTO budgets (user_email, name) VALUES (?, ?)", (email, budget_name))
        cursor.execute("""
            INSERT INTO budget_elements (user_email, budget_name, name, path, parent_path, amount)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (email, budget_name, budget_name, budget_name, None, 0))
        db.commit()
    finally:
        db.close()

def get_user_budgets(email):
    """
    Retrieves all budgets associated with a user's email address.
    Args:
        email (str): The user's email address.
    Returns:
        list of str: A list of budget names associated with the user.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT name FROM budgets WHERE user_email = ?", (email,))
        return [row[0] for row in cursor.fetchall()]
    finally:
        db.close()

def delete_budget_and_elements(email, budget_name):
    """
    Deletes a budget and all its associated elements from the database.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget to delete.
    Returns:
        None
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("DELETE FROM income_sources WHERE user_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budget_elements WHERE user_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budget_keywords WHERE user_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budget_viewers WHERE owner_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budget_editors WHERE owner_email = ? AND budget_name = ?", (email, budget_name))
        cursor.execute("DELETE FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
        db.commit()
    finally:
        db.close()

def budget_exists(email, budget_name):
    """
    Checks if a budget exists for a given user.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
    Returns:
        bool: True if the budget exists, False otherwise.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM budgets WHERE user_email = ? AND name = ?", (email, budget_name))
        return cursor.fetchone() is not None
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            UPDATE budgets SET status = ?
            WHERE user_email = ? AND name = ?
        """, (status, email, budget_name))
        db.commit()
    finally:
        db.close()

def get_budget_status(email, budget_name):
    """
    Retrieves the visibility status of a budget.
    Args:
        email (str): The user's email address.
        budget_name (str): The name of the budget.
    Returns:
        str or None: The status ('public' or 'private') if found, otherwise None.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT status FROM budgets WHERE user_email = ? AND name = ?
        """, (email, budget_name))
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

def get_budget_last_updated(requester_email, owner_email, budget_name):
    """
    Retrieves the last updated timestamp of a budget, considering visibility rules and 
    invited access.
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
    db = get_db_connection()
    try:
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
    finally:
        db.close()
