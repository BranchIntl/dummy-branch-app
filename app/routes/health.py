from flask import Blueprint, jsonify, current_app
from sqlalchemy import text
from ..db import SessionContext
import time
import os

bp = Blueprint("health", __name__)

START_TIME = time.time()

@bp.route("/health", methods=["GET"])
def health():
    uptime = round(time.time() - START_TIME, 2)
    current_app.logger.info("Health endpoint called")

    try:
        with SessionContext() as session:
            session.execute(text("SELECT 1"))
        db_status = "up"
        current_app.logger.info("Database check passed")
    except Exception:
        db_status = "down"
        current_app.logger.error("Database check failed")

    return jsonify({
        "status": "ok" if db_status == "up" else "error",
        "database": db_status,
        "uptime_seconds": uptime,
        "environment": os.getenv("FLASK_ENV", "unknown")
    })
