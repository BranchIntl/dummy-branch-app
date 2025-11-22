# app/config.py
"""
Application configuration.

- Reads configuration from environment variables (so secrets are never committed).
- Creates a SQLAlchemy Engine and exposes it on the Config instance as `ENGINE`.
- Uses pool_pre_ping to avoid stale connections.
"""

import os
from sqlalchemy import create_engine

class Config:
    # General app settings
    ENV = os.getenv("FLASK_ENV", "production")
    DEBUG = ENV != "production"
    SECRET_KEY = os.getenv("SECRET_KEY", "please-change-me")  # override in env/secrets

    # Database - prefer DATABASE_URL from environment (12-factor)
    # Example: postgresql://user:password@host:5432/dbname
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://user:pass@localhost:5432/db"  # safe default for local dev (change it)
    )

    # SQLAlchemy engine (created at runtime in __init__)
    # Use pool_pre_ping to avoid errors with stale connections in long-running processes.
    def __init__(self):
        # Create a SQLAlchemy Engine and attach to this Config instance so it can be
        # accessed from Flask via current_app.config["ENGINE"] in routes/health.py.
        # We do not enable echo by default; enable if DEBUG is True.
        engine_kwargs = {
            "pool_pre_ping": True,
        }
        if self.DEBUG:
            # Optional: enable SQL echo when in debug for local development.
            engine_kwargs["echo"] = False

        self.ENGINE = create_engine(self.DATABASE_URL, **engine_kwargs)

    # Add other configuration values your app needs below
    # e.g., third-party API endpoints, caching, etc.
    # They should be read from env vars to keep secrets out of source control.

