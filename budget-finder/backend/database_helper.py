import sqlite3
from flask import g

DATABASE = "database.db"

def get_database():
    """ Gets the database """
    db = getattr(g, 'db', None)
    if db is None:
        db = g.db = sqlite3.connect(DATABASE)
    return db
