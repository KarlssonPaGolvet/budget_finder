"""
This module initializes the route blueprints for the Flask application.
"""
from .authorization_routes import authorization_bp
from .user_routes import user_bp
from .budget_routes import budget_bp
from .element_routes import element_bp
from .income_routes import income_bp
from .keyword_routes import keyword_bp
from .search_routes import search_bp
from .review_routes import review_bp
from .save_routes import save_bp
from .invitation_routes import invitation_bp
from .editor_routes import editor_bp

def register_routes(app):
    """
    Registers all route blueprints with the Flask application.
    This function imports all route modules and registers them to the app.
    :param app: Flask application instance
    """
    app.register_blueprint(authorization_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(element_bp)
    app.register_blueprint(income_bp)
    app.register_blueprint(keyword_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(save_bp)
    app.register_blueprint(invitation_bp)
    app.register_blueprint(editor_bp)
