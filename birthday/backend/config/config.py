import os
from pathlib import Path


class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-this')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///birthday.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Additional common config
    DEBUG = False
    TESTING = False

    @classmethod
    def init_app(cls, app):
        """Initialize application with this config"""
        pass


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{Path(__file__).parent.parent}/birthday_dev.db'
    )


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SECRET_KEY = 'test-secret-key'


class ProductionConfig(Config):
    """Production configuration with runtime validation"""

    @classmethod
    def init_app(cls, app):
        """Initialize and validate production config"""
        Config.init_app(app)

        # Validate required production environment variables
        if not os.environ.get('DATABASE_URL'):
            raise ValueError("DATABASE_URL must be set in production")

        if not os.environ.get('SECRET_KEY'):
            raise ValueError("SECRET_KEY must be set in production")

    # Production-specific settings
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    SECRET_KEY = os.environ.get('SECRET_KEY')


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
