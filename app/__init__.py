from flask import Flask

from .config import Config
from flask import jsonify
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
# import your db instance; adjust if named differently
from .models import db


def create_app() -> Flask:
    app = Flask(__name__)
    @app.route("/health")
    def health():
        try:
            with db.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return jsonify(status="ok"), 200
        except SQLAlchemyError as e:
            return jsonify(status="error", reason=str(e)), 500
    

    app.config.from_object(Config())

    # Lazy imports to avoid circular deps during app init
    from .routes.health import bp as health_bp
    from .routes.loans import bp as loans_bp
    from .routes.stats import bp as stats_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(loans_bp, url_prefix="/api")
    app.register_blueprint(stats_bp, url_prefix="/api")

    return app
