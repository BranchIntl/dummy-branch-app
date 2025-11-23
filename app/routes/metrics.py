from flask import Blueprint, request, Response, g, current_app
from prometheus_client import Counter, Histogram, generate_latest
import time

metrics_bp = Blueprint("metrics", __name__)

# Counters and histograms
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint"]
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "Request latency in seconds",
    ["endpoint"]
)

@metrics_bp.before_app_request
def before_request():
    """Store start time and increment request counter."""
    g.start_time = time.time()
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.path
    ).inc()
    current_app.logger.debug("Incremented request count for %s %s", request.method, request.path)

@metrics_bp.after_app_request
def after_request(response):
    """Measure request latency and record it in the histogram."""
    try:
        latency = time.time() - g.start_time
        REQUEST_LATENCY.labels(endpoint=request.path).observe(latency)
        current_app.logger.debug("Recorded latency %.4fs for %s", latency, request.path)
    except Exception as e:
        current_app.logger.warning("Failed to record metrics for %s: %s", request.path, e)
    return response

@metrics_bp.route("/metrics")
def metrics():
    """Expose metrics in Prometheus format."""
    current_app.logger.info("Metrics endpoint called")
    return Response(generate_latest(), mimetype="text/plain")
