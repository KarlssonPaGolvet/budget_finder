"""
This module defines utilioty functions for saving and retrieving public budget snapshots.
It includes functions for generating a public budget snapshot, saving it for a user,
retrieving saved budgets, and deleting specific saved budgets.
"""
import json
from .connection import get_db_connection
from .income import get_income_sources
from .keywords import get_keywords
from .elements import get_budget_element_amount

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT name, amount, path, parent_path, status
            FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND path = ? AND status = 'public'
        """, (owner_email, budget_name, budget_name))
        row = cursor.fetchone()
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT name, amount, path, parent_path, status
            FROM budget_elements
            WHERE user_email = ? AND budget_name = ? AND parent_path = ? AND status = 'public'
        """, (owner_email, budget_name, path))
        rows = cursor.fetchall()
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

def get_all_saved_budgets_for_user(user_email):
    """
    Retrieves all saved budgets for a specific user.
    Args:
        user_email (str): The email of the user.
    Returns:
        list of dict: Each dictionary contains saved budget data including original owner email,
                        original budget name, saved name, and saved timestamp.
    """
    db = get_db_connection()
    try:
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
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT snapshot_json
            FROM saved_budgets
            WHERE user_email = ? AND original_owner_email = ? AND original_budget_name = ?
        """, (user_email, original_owner_email, original_budget_name))
        row = cursor.fetchone()
        return json.loads(row[0]) if row else None
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM saved_budgets
            WHERE user_email = ? AND original_owner_email = ? AND original_budget_name = ?
        """, (user_email, original_owner_email, original_budget_name))
        db.commit()
        return cursor.rowcount > 0
    finally:
        db.close()
