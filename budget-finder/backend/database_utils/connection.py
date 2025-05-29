"""
This module defines a utility function to establish a connection to an SQLite database.
"""
import sqlite3

DATABASE = 'database.db'

def get_db_connection():
    """
    Establishes a connection to the SQLite database.
    Returns:
        sqlite3.Connection: A connection object to the SQLite database.
    Raises:
        sqlite3.Error: If there is an error connecting to the database.
    """
    return sqlite3.connect(DATABASE)
