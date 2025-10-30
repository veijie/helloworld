import os
import sys

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app

# Create the Flask app
app = create_app()

if __name__ == '__main__':
    # Get port from environment or default to 5000
    port = int(os.environ.get('PORT', 5000))

    # Run the application
    app.run(
        host='0.0.0.0',
        port=port,
        debug=app.config.get('DEBUG', False)
    )
