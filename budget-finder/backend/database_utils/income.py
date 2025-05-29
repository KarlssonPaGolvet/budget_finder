"""
This module defines utility functions for income source management in a database.
It includes functions for adding, retrieving, and deleting income sources associated with 
budget elements.
"""
from .connection import get_db_connection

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO income_sources (user_email, budget_name, element_path, source_name, amount)
            VALUES (?, ?, ?, ?, ?)
        """, (email, budget_name, element_path, source_name, amount))
        db.commit()
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM income_sources
            WHERE user_email = ? AND budget_name = ? AND element_path = ? AND source_name = ?
        """, (email, budget_name, element_path, source_name))
        db.commit()
    finally:
        db.close()
