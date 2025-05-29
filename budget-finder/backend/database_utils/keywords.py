"""
This module defines utility functions for keyword management in a budget system.
It includes functions for replacing keywords for a budget and retrieving keywords 
associated with a budget, considering visibility rules.
"""
from .connection import get_db_connection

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
        raise ValueError(f"Maximum of 10 keywords allowed, got {len(new_keywords)}.")
    db = get_db_connection()
    try:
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
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()
