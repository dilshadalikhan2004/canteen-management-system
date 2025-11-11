# type: ignore
from flask import Flask, render_template, redirect, url_for
from flask_login import current_user
from flask_migrate import Migrate
from models import db, login_manager
from routes import auth_bp, user_bp, provider_bp, admin_bp
from config import config
import os


def create_app(config_name='development'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate = Migrate(app, db)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(provider_bp)
    app.register_blueprint(admin_bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Register template filters
    register_template_filters(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Home route
    @app.route('/')
    def index():
        """Landing page"""
        if current_user.is_authenticated:
            # Redirect based on user role
            if current_user.role == 'user':
                return redirect(url_for('user.dashboard'))
            elif current_user.role == 'provider':
                return redirect(url_for('provider.dashboard'))
            elif current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
        
        return render_template('index.html')
    
    return app


def register_template_filters(app):
    """Register custom Jinja2 template filters"""
    from utils.helpers import (
        format_currency, 
        format_datetime, 
        format_date,
        get_order_status_badge_class
    )
    
    app.jinja_env.filters['currency'] = format_currency
    app.jinja_env.filters['datetime'] = format_datetime
    app.jinja_env.filters['date'] = format_date
    app.jinja_env.filters['status_badge'] = get_order_status_badge_class


def register_error_handlers(app):
    """Register error handlers for common HTTP errors"""
    
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500


# Create an app instance for Flask CLI commands
app = create_app()