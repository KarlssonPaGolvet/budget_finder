"""
This module defines utility functions for user authentication and token management.
It includes functions for hashing passwords, checking passwords, and generating random tokens.
"""
import random
import string
import bcrypt

def hash_password(password: str) -> str:
    """
    Hashes a password using bcrypt.
    Args:
        password (str): The password to hash.
    Returns:
        str: The hashed password.
    """
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    return hashed.decode('utf-8')

def check_password(password: str, hashed_password: str) -> bool:
    """
    Checks if the provided password matches the hashed password.
    Args:
        password (str): The plain-text password to check.
        hashed_password (str): The hashed password to compare against.
    Returns:
        bool: True if the password matches, False otherwise.
    """
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def generate_token(length=36):
    """
    Generates a random alphanumeric token of specified length.
    Args:
        length (int): The length of the token to generate.
    Returns:
        str: The generated token.
    """
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
