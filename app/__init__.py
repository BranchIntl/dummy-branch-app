from flask import Flask
import logging
from .config import Config
from .logging_config import setup_logging

def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config())

    logger = setup_logging()
    app.logger.handlers = logger.handlers 
    app.logger.setLevel(logger.level)
    app.logger.propagate = True  

    # Lazy imports to avoid circular deps during app init
    from .routes.health import bp as health_bp
    from .routes.loans import bp as loans_bp
    from .routes.stats import bp as stats_bp
    from .routes.metrics import metrics_bp as metrics_bp 

    app.register_blueprint(health_bp)
    app.register_blueprint(loans_bp, url_prefix="/api")
    app.register_blueprint(stats_bp, url_prefix="/api")
    app.register_blueprint(metrics_bp)

    return app
