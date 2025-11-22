from flask import Flask
from .config import Config

from .observability import before, after, logger
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config())

    # Register request hooks
    app.before_request(before)
    app.after_request(after)

    # Blueprints
    from .routes.health import bp as health_bp
    from .routes.loans import bp as loans_bp
    from .routes.stats import bp as stats_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(loans_bp, url_prefix="/api")
    app.register_blueprint(stats_bp, url_prefix="/api")

    # Prometheus /metrics endpoint
    app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {
        "/metrics": make_wsgi_app()
    })

    logger.info("Application initialized with observability")

    return app

