import sqlite3
from flask import g
import random
import string

DATABASE = "database.db"

def get_database():
    """ Gets the database """
    db = getattr(g, 'db', None)
    if db is None:
        db = g.db = sqlite3.connect(DATABASE)
    return db

def generate_token(length=36):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
