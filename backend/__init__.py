"""Backend package for the CyberGuard 2.0 modular monolith."""

from flask import Flask
from config import Config
from backend.database import db
from backend.routes.health import health_bp


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    app.register_blueprint(health_bp, url_prefix="/api/v1")

    return app

