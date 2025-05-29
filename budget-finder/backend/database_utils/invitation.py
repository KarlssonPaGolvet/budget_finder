"""
This module defines utility functions for viewer and editor management in a budget system.
It includes functions for adding viewers/editors, retrieving budgets/viewers/editors, 
deleting viewers/editors, and checking if a user is an editor for a budget.
"""
from .connection import get_db_connection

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

def get_budgets_for_viewer(viewer_email):
    """
    Retrieves all budgets that a viewer can access.
    Args:
        viewer_email (str): The email of the viewer.
    Returns:
        list of tuples: Each tuple contains (owner_email, budget_name) for budgets the viewer can access.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT owner_email, budget_name FROM budget_viewers
            WHERE viewer_email = ?
        """, (viewer_email,))
        return cursor.fetchall()
    finally:
        db.close()

def get_viewers_for_budget(owner_email, budget_name):
    """
    Retrieves all viewers for a specific budget.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
    Returns:
        list of str: A list of viewer emails who can view the budget.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT viewer_email FROM budget_viewers
            WHERE owner_email = ? AND budget_name = ?
        """, (owner_email, budget_name))
        return [row[0] for row in cursor.fetchall()]
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM budget_viewers
            WHERE owner_email = ? AND budget_name = ? AND viewer_email = ?
        """, (owner_email, budget_name, viewer_email))
        db.commit()
        rows_deleted = cursor.rowcount
        return rows_deleted > 0
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

def get_budgets_for_editor(editor_email):
    """
    Retrieves all budgets that an editor can access.
    Args:
        editor_email (str): The email of the editor.
    Returns:
        list of tuples: Each tuple contains (owner_email, budget_name) for budgets the editor can access.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT owner_email, budget_name FROM budget_editors
            WHERE editor_email = ?
        """, (editor_email,))
        return cursor.fetchall()
    finally:
        db.close()

def get_editors_for_budget(owner_email, budget_name):
    """
    Retrieves all editors for a specific budget.
    Args:
        owner_email (str): The email of the budget owner.
        budget_name (str): The name of the budget.
    Returns:
        list of str: A list of editor emails who can edit the budget.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT editor_email FROM budget_editors
            WHERE owner_email = ? AND budget_name = ?
        """, (owner_email, budget_name))
        return [row[0] for row in cursor.fetchall()]
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM budget_editors
            WHERE owner_email = ? AND budget_name = ? AND editor_email = ?
        """, (owner_email, budget_name, editor_email))
        db.commit()
        rows_deleted = cursor.rowcount
        return rows_deleted > 0
    finally:
        db.close()
    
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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT 1 FROM budget_editors
            WHERE owner_email = ? AND budget_name = ? AND editor_email = ?
        """, (owner_email, budget_name, requester_email))
        return cursor.fetchone() is not None
    finally:
        db.close()
