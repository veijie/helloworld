# Birthday Backend

Flask-based backend API for the Birthday application.

## Fixed Issues

### Production Config Errors

**Problem:** The application was raising `ValueError` exceptions at import time when defining the `ProductionConfig` class, even in development mode. This prevented the application from starting in any environment.

**Solution:** Moved validation logic from class definition (import time) to the `init_app()` method (runtime). Now the validation only runs when production configuration is actually used.

## Setup

### 1. Install Dependencies

```bash
cd birthday/backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On Unix or MacOS
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` to set your configuration:

- **Development**: No changes needed, defaults work fine
- **Production**: MUST set `SECRET_KEY` and `DATABASE_URL`

Generate a secure secret key:

```bash
python -c 'import secrets; print(secrets.token_hex(32))'
```

### 3. Run the Application

```bash
# Development mode (default)
python run.py

# Production mode
# IMPORTANT: Set required environment variables first!
export FLASK_ENV=production
export SECRET_KEY=your-secret-key-here
export DATABASE_URL=postgresql://user:pass@localhost/dbname
python run.py
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `FLASK_ENV` | No | `development` | Environment: development, testing, or production |
| `SECRET_KEY` | **Yes** (production) | `dev-secret-key-change-this` | Secret key for sessions and security |
| `DATABASE_URL` | **Yes** (production) | SQLite | Database connection string |
| `PORT` | No | `5000` | Server port |

## Configuration Classes

- **DevelopmentConfig**: Debug enabled, SQLite database
- **TestingConfig**: Testing mode, in-memory SQLite
- **ProductionConfig**: Validates required env vars at runtime

## Project Structure

```
birthday/backend/
├── app/
│   └── __init__.py       # Flask app factory
├── config/
│   └── config.py         # Configuration classes
├── .env.example          # Example environment variables
├── requirements.txt      # Python dependencies
├── run.py               # Application entry point
└── README.md            # This file
```

## API Endpoints

- `GET /` - Health check endpoint
  - Returns: `{"message": "Birthday API is running", "environment": "development"}`

## Development

The application uses Flask's application factory pattern. To extend functionality:

1. Create blueprints in `app/routes/`
2. Register them in `app/__init__.py`
3. Add models in `app/models/`

## Troubleshooting

### "SECRET_KEY must be set in production"

This error now only appears when:
1. `FLASK_ENV=production` is set, AND
2. `SECRET_KEY` environment variable is not set

**Solution**: Set the `SECRET_KEY` environment variable before running in production mode.

### "DATABASE_URL must be set in production"

This error now only appears when:
1. `FLASK_ENV=production` is set, AND
2. `DATABASE_URL` environment variable is not set

**Solution**: Set the `DATABASE_URL` environment variable before running in production mode.
