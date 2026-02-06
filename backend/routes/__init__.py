from flask import Blueprint

# Import route blueprints
from .client_routes import client_bp
from .admin_routes import admin_bp
from .health_routes import health_bp
from .auth_routes import auth_bp
from .client_auth_routes import client_auth_bp

__all__ = ['client_bp', 'admin_bp', 'health_bp', 'auth_bp', 'client_auth_bp']
