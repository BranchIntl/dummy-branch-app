from flask import Blueprint, jsonify
from sqlalchemy import text
from ..db import SessionContext
import logging

bp = Blueprint("health", __name__)
logger = logging.getLogger(__name__)

@bp.route("/health", methods=["GET"])
def health():
    """
    Health check endpoint that verifies:
    - API is running
    - Database connectivity
    """
    health_status = {
        "status": "ok",
        "checks": {
            "api": "ok",
            "database": "unknown"
        }
    }
    
    # Check database connectivity
    try:
        with SessionContext() as session:
            result = session.execute(text("SELECT 1"))
            result.scalar()
        health_status["checks"]["database"] = "ok"
        logger.info("Health check passed: API and database are healthy")
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["checks"]["database"] = "error"
        health_status["error"] = str(e)
        logger.error(f"Health check failed: Database connection error - {e}", exc_info=True)
        return jsonify(health_status), 503
    
    return jsonify(health_status), 200
