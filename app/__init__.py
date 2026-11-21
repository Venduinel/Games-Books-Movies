import os
from flask import Flask


def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)

    default_data_file = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "data.json")
    )

    app.config.from_mapping(
        SECRET_KEY="dev-secret-key",
        DATA_FILE=default_data_file,
    )

    if test_config:
        app.config.update(test_config)

    from app.routes import api_bp, ui_bp

    app.register_blueprint(api_bp)
    app.register_blueprint(ui_bp)

    @app.route("/ping")
    def ping():
        return {"status": "ok"}

    return app
