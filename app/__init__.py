import os
import logging
import json
from datetime import datetime
from flask import Flask, request, g
from werkzeug.middleware.proxy_fix import ProxyFix

from .config import Config

class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add request context if available
        if hasattr(g, 'request_id'):
            log_data["request_id"] = g.request_id
        
        if request:
            log_data["request"] = {
                "method": request.method,
                "path": request.path,
                "remote_addr": request.remote_addr,
            }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, 'extra_fields'):
            log_data.update(record.extra_fields)
        
        return json.dumps(log_data)

def setup_logging(app: Flask):
    """Configure logging based on environment"""
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    log_format = os.getenv("LOG_FORMAT", "json").lower()
    
    # Remove default handlers
    for handler in app.logger.handlers[:]:
        app.logger.removeHandler(handler)
    
    # Create console handler
    handler = logging.StreamHandler()
    handler.setLevel(getattr(logging, log_level, logging.INFO))
    
    # Set formatter
    if log_format == "json":
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    handler.setFormatter(formatter)
    app.logger.addHandler(handler)
    app.logger.setLevel(getattr(logging, log_level, logging.INFO))
    
    # Set log level for werkzeug
    logging.getLogger('werkzeug').setLevel(logging.WARNING)

def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config())
    
    # Setup logging
    setup_logging(app)
    
    # Trust proxy headers (for nginx)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)
    
    # Request ID middleware
    import uuid
    @app.before_request
    def before_request():
        g.request_id = request.headers.get('X-Request-ID', str(uuid.uuid4()))
    
    # Metrics and logging middleware
    import time
    
    @app.before_request
    def before_request_metrics():
        g.start_time = time.time()
    
    @app.after_request
    def after_request(response):
        # Logging
        app.logger.info(
            "Request completed",
            extra={
                "extra_fields": {
                    "status_code": response.status_code,
                    "response_size": response.content_length,
                }
            }
        )
        response.headers['X-Request-ID'] = g.request_id
        
        # Metrics (lazy import to avoid circular dependency)
        try:
            from .routes.metrics import (
                http_requests_total,
                http_request_duration_seconds,
                http_response_size_bytes,
                http_request_size_bytes
            )
            
            duration = time.time() - g.start_time
            endpoint = request.endpoint or request.path
            
            http_requests_total.labels(
                method=request.method,
                endpoint=endpoint,
                status=response.status_code
            ).inc()
            
            http_request_duration_seconds.labels(
                method=request.method,
                endpoint=endpoint
            ).observe(duration)
            
            if request.content_length:
                http_request_size_bytes.labels(
                    method=request.method,
                    endpoint=endpoint
                ).observe(request.content_length)
            
            if response.content_length:
                http_response_size_bytes.labels(
                    method=request.method,
                    endpoint=endpoint
                ).observe(response.content_length)
        except ImportError:
            # Metrics not available, skip
            pass
        
        return response

    # Lazy imports to avoid circular deps during app init
    from .routes.health import bp as health_bp
    from .routes.loans import bp as loans_bp
    from .routes.stats import bp as stats_bp
    from .routes.metrics import bp as metrics_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(loans_bp, url_prefix="/api")
    app.register_blueprint(stats_bp, url_prefix="/api")
    app.register_blueprint(metrics_bp)

    return app
