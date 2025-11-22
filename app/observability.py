import logging
import uuid
import time
from flask import request, g, has_request_context
from pythonjsonlogger import jsonlogger
from prometheus_client import Counter, Histogram, Gauge

# JSON Logger ---------------------------------------
def setup_json_logger(name="app"):
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = jsonlogger.JsonFormatter(
            '%(asctime)s %(levelname)s %(message)s %(request_id)s %(path)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.setLevel(logging.INFO)
    return logger


logger = setup_json_logger()

class RequestContextFilter(logging.Filter):
    def filter(self, record):
        # Only try to attach request-scoped fields if we're inside a request context.
        try:
            if has_request_context():
                record.request_id = getattr(g, "request_id", None)
                record.path = request.path
            else:
                record.request_id = None
                record.path = None
        except Exception:
            # Be paranoid: don't let logging fail the app.
            record.request_id = None
            record.path = None
        return True

logger.addFilter(RequestContextFilter())

# Prometheus Metrics ---------------------------------
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "http_request_latency_seconds",
    "Request latency",
    ["method", "endpoint"],
)

DB_UP = Gauge("db_up", "Database Connectivity: 1=Up, 0=Down")


# Hooks ------------------------------------------------
def before():
    g.request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    g.start_time = time.time()


def after(response):
    try:
        latency = time.time() - g.start_time
        REQUEST_LATENCY.labels(request.method, request.path).observe(latency)
        REQUEST_COUNT.labels(request.method, request.path, response.status_code).inc()
        response.headers["X-Request-ID"] = g.request_id
    except Exception:
        pass

    return response

