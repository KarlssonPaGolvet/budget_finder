"""
This module defines utility functions for review management in a budget system.
It includes functions for adding, deleting, and retrieving budget reviews,
as well as calculating average ratings for budgets.
"""
from datetime import datetime, timezone
from .connection import get_db_connection
from .users import get_user_by_email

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO budget_reviews (owner_email, budget_name, reviewer_email, timestamp, rating, text)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(owner_email, budget_name, reviewer_email)
            DO UPDATE SET timestamp = excluded.timestamp, rating = excluded.rating, text = excluded.text
        """, (owner_email, budget_name, reviewer_email, timestamp, rating, text))
        db.commit()
    finally:
        db.close()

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
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            DELETE FROM budget_reviews
            WHERE owner_email = ? AND budget_name = ? AND reviewer_email = ?
        """, (owner_email, budget_name, requester_email))
        db.commit()
        return cursor.rowcount > 0
    finally:
        db.close()

def get_budget_reviews(owner_email, budget_name):
    """
    Retrieves all reviews for a budget.
    Args:
        owner_email (str): Owner of the budget being reviewed.
        budget_name (str): Name of the budget.
    Returns:
        list of dict: Each dictionary contains review data including reviewer email, timestamp, rating, and text.
    """
    db = get_db_connection()
    try:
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
    finally:
        db.close()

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
    db = get_db_connection()
    try:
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
    finally:
        db.close()

def get_average_rating(owner_email, budget_name):
    """
    Retrieves the average rating for a budget.
    Args:
        owner_email (str): Owner of the budget being reviewed.
        budget_name (str): Name of the budget.
    Returns:
        float: The average rating for the budget, or 0 if no reviews exist.
    """
    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute("""
            SELECT AVG(rating)
            FROM budget_reviews
            WHERE owner_email = ? AND budget_name = ?
        """, (owner_email, budget_name))
        result = cursor.fetchone()
        return result[0] if result and result[0] is not None else 0
    finally:
        db.close()
