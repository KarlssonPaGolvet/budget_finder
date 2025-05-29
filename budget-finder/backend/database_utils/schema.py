"""
This module initializes the database by creating necessary tables if they do not exist.
"""
import os
from .connection import get_db_connection

def init_db():
    """
    Initializes the database by creating tables if they do not exist.
    """
    schema_path = os.path.join(os.path.dirname(__file__), '..', 'schema.sql')
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    db = get_db_connection()
    db.executescript(schema_sql)
    db.close()
