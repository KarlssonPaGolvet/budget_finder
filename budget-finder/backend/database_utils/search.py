"""
This module defines utility functions for searching public budgets in a database.
It includes functions for searching budgets by keywords, retrieving budget owners, and fetching
all budget elements for public display.
"""
from .connection import get_db_connection

def search_public_budgets_by_keywords(keywords):
    """
    Searches for public budgets that match any of the provided keywords.
    Args:
        keywords (list of str): List of keywords to search for.
    Returns:
        list of dict: Each dictionary contains 'name' and 'owner_email' of the matching budgets.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        placeholders = ','.join('?' for _ in keywords)
        cursor.execute(f"""
            SELECT DISTINCT b.name, b.user_email, b.last_updated
            FROM budgets b
            JOIN budget_keywords k ON b.user_email = k.user_email AND b.name = k.budget_name
            WHERE b.status = 'public' AND k.keyword IN ({placeholders})
        """, keywords)
        return [{'name': row[0], 'owner_email': row[1], 'last_updated': row[2]} for row in cursor.fetchall()]
    finally:
        db.close()

def get_owner_of_public_budget(budget_name):
    """
    Retrieves the owner of a public budget by its name.
    Args:
        budget_name (str): The name of the budget.
    Returns:
        str or None: The email of the budget owner if found, otherwise None.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT user_email FROM budgets
            WHERE name = ? AND status = 'public'
        """, (budget_name,))
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT name, amount, path, parent_path, status FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND parent_path = ?
        """, (owner_email, budget_name, parent_path))
        return cursor.fetchall()
    finally:
        db.close()

def get_public_budget_owner_username(budget_name, owner_email):
    """
    Retrieves the username of the owner of a public budget.
    Args:
        budget_name (str): The name of the budget.
        owner_email (str): The email of the budget owner.
    Returns:
        str or None: The username of the budget owner if the budget is public, otherwise None.
    """
    db = get_db_connection()
    try:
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
    finally:
        db.close()
