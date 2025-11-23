import logging
import sys
import os
from pythonjsonlogger import jsonlogger
from flask import g, request

def setup_logging():
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    log_format = os.getenv("LOG_FORMAT", "console").lower()

    logger = logging.getLogger()
    logger.setLevel(log_level)

    handler = logging.StreamHandler(sys.stdout)

    if log_format == "json":
        formatter = jsonlogger.JsonFormatter(
            "%(asctime)s %(levelname)s %(name)s %(message)s %(request_id)s %(endpoint)s"
        )
    else:
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
        )

    handler.setFormatter(formatter)
    logger.addHandler(handler)

    if log_format == "json":
        logger.addFilter(request_context_filter())

    return logger


def request_context_filter():
    def filter(record):
        try:
            record.request_id = getattr(g, "request_id", "unknown")
            record.endpoint = request.path
        except RuntimeError:
            # Outside request context
            record.request_id = "none"
            record.endpoint = "none"
        return True
    return filter
