import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config.config import config

db = SQLAlchemy()


def create_app(config_name=None):
    """Application factory pattern"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)

    # Load configuration
    config_obj = config.get(config_name, config['default'])
    app.config.from_object(config_obj)

    # Initialize the config (this is where production validation happens)
    config_obj.init_app(app)

    # Initialize extensions
    db.init_app(app)

    # Register blueprints here
    # from app.routes import main_bp
    # app.register_blueprint(main_bp)

    @app.route('/')
    def index():
        return {'message': 'Birthday API is running', 'environment': config_name}

    return app
