from flask import Flask
from dotenv import load_dotenv
import os
import logging

def create_app():
    # Load environment variables from .env file
    load_dotenv()
    
    app = Flask(__name__)
    
    # Load configuration from environment variables
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['DB_HOST'] = os.getenv('DB_HOST')
    app.config['DB_PORT'] = os.getenv('DB_PORT')
    app.config['DB_NAME'] = os.getenv('DB_NAME')
    app.config['DB_USER'] = os.getenv('DB_USER')
    app.config['DB_PASSWORD'] = os.getenv('DB_PASSWORD')
    app.config['ANTHROPIC_API_KEY'] = os.getenv('ANTHROPIC_API_KEY')
    app.config['FLASK_DEBUG'] = os.getenv('FLASK_DEBUG', 'True')  # Updated from FLASK_ENV
    
    # Configure session
    app.config['SESSION_PERMANENT'] = True
    app.config['PERMANENT_SESSION_LIFETIME'] = 86400  # 24 hours
    
    # Set up logging for the app
    if not app.logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        app.logger.addHandler(handler)
        app.logger.setLevel(logging.DEBUG)
    
    # Debug: Print loaded config (remove in production)
    print(f"Loaded DB config: {app.config['DB_HOST']}:{app.config['DB_PORT']}/{app.config['DB_NAME']} as {app.config['DB_USER']}")
    
    # Initialize session management
    from app.services.session_manager import SessionMiddleware
    
    @app.before_request
    def before_request():
        SessionMiddleware.before_request()
    
    @app.after_request
    def after_request(response):
        return SessionMiddleware.after_request(response)
    
    # Add template context processors for session data
    @app.context_processor
    def inject_session_data():
        from flask import g
        return {
            'session_info': getattr(g, 'session_info', None),
            'workspace_info': getattr(g, 'workspace_info', None),
            'user_preferences': getattr(g, 'user_preferences', {}),
            'has_workspace': getattr(g, 'workspace_info', None) is not None
        }
    
    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.reports import reports_bp
    from app.routes.settings import settings_bp
    from app.routes.workspaces import workspaces_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(settings_bp, url_prefix='/settings')
    app.register_blueprint(workspaces_bp)
    
    return app