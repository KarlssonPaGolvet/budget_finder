"""
This module initializes the Flask-SocketIO instance for handling WebSocket connections.
"""
from flask_socketio import SocketIO

socketio = SocketIO(cors_allowed_origins="*")
