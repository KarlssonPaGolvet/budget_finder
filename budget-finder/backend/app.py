from flask import Flask
from flask_cors import CORS
from socket_handler import socketio
from routes import register_routes
from database_utils import init_db
from flask_socketio import join_room

app = Flask(__name__)
CORS(app)
socketio.init_app(app)

register_routes(app)

@socketio.on('join_budget')
def handle_join_budget(data):
    """
    Handles the socket event to join a specific budget room.
    Expects:
        - 'budget_name': Name of the budget.
        - 'owner_email': Email of the budget owner.
    """
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    if budget_name and owner_email:
        room = f'{owner_email}:{budget_name}'
        join_room(room)

if __name__ == '__main__':
    init_db()
    socketio.run(app, debug=True)
