from pathlib import Path

from flask import Flask, jsonify, send_from_directory

from config import Config
from .extensions import cors, db, migrate
from .routes import api_bp


def create_app(config_class=Config):
    base_dir = Path(__file__).resolve().parent.parent
    frontend_dir = base_dir / "frontend"

    app = Flask(
        __name__,
        static_folder=str(frontend_dir),
        static_url_path="",
    )
    app.config.from_object(config_class)

    # Ensure SQLite instance folder exists for local development.
    (base_dir / "instance").mkdir(exist_ok=True)

    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so Flask-Migrate can discover metadata.
    from . import models  # noqa: F401

    app.register_blueprint(api_bp, url_prefix="/api")

    @app.get("/")
    def dashboard():
        return send_from_directory(app.static_folder, "index.html")

    @app.errorhandler(413)
    def payload_too_large(_error):
        return jsonify({"error": "payload_too_large", "message": "Request body is too large."}), 413

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "not_found"}), 404

    return app
