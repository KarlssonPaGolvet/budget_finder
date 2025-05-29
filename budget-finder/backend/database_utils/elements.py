"""
This module defines utility functions for budget element management in a database.
It includes functions for inserting, retrieving, deleting, updating, and managing budget elements,
as well as handling visibility status and hierarchical relationships between elements.
"""
from .connection import get_db_connection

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO budget_elements (user_email, budget_name, name, amount, path, parent_path)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (email, budget_name, element_name, amount, path, parent_path))
        db.commit()
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            UPDATE budget_elements SET amount = ?
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (new_amount, email, budget_name, path))
        db.commit()
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT status FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (email, budget_name, path))
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            UPDATE budget_elements
            SET status = ?
            WHERE user_email = ? AND budget_name = ? AND path = ?
        """, (status, email, budget_name, path))
        db.commit()
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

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
        db = get_db_connection()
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
