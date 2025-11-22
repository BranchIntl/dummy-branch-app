from flask import Blueprint, jsonify
from sqlalchemy import text
from app.observability import logger, DB_UP
from flask import current_app

bp = Blueprint("health", __name__, url_prefix="/health")

@bp.get("/")
def health():
    engine = current_app.config["ENGINE"]  # We'll add this in config/load
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        DB_UP.set(1)
        return jsonify(status="ok", db="up"), 200
    except Exception as e:
        logger.exception("DB health check failed")
        DB_UP.set(0)
        return jsonify(status="error", db="down", message=str(e)), 500

