from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config.config import config
import os

def create_app(config_name=None):
    """应用工厂"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    from app.models import db
    db.init_app(app)

    # CORS
    CORS(app, origins=app.config['CORS_ORIGINS'])

    # JWT
    jwt = JWTManager(app)

    # Register blueprints
    from app.routes import auth, users, organizations, birthdays, excel_import, share

    app.register_blueprint(auth.bp, url_prefix='/api/auth')
    app.register_blueprint(users.bp, url_prefix='/api/users')
    app.register_blueprint(organizations.bp, url_prefix='/api/organizations')
    app.register_blueprint(birthdays.bp, url_prefix='/api/birthdays')
    app.register_blueprint(excel_import.bp, url_prefix='/api/excel')
    app.register_blueprint(share.bp, url_prefix='/api/share')

    # Create tables
    with app.app_context():
        db.create_all()

    # Health check
    @app.route('/health')
    def health():
        return {'status': 'ok'}, 200

    return app
