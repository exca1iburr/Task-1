"""Flask application factory for the rule-based chatbot API."""

import os

from flask import Flask
from flask_cors import CORS

from backend.routes.chat import chat_bp


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)

    allowed_origins = os.environ.get(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    CORS(app, resources={r"/api/*": {"origins": [o.strip() for o in allowed_origins if o.strip()]}})

    app.register_blueprint(chat_bp)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
