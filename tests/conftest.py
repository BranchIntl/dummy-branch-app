import os
import subprocess

import pytest
from sqlalchemy import text


_DEFAULT_DATABASE_URL = "postgresql+psycopg2://postgres:postgres@localhost:5433/microloans"

# app/db.py creates the SQLAlchemy engine at import time, so ensure DATABASE_URL
# is set for the *current* pytest process before any app modules are imported.
os.environ.setdefault("DATABASE_URL", _DEFAULT_DATABASE_URL)


@pytest.fixture(scope="session")
def database_url() -> str:
    # CI sets this; locally you can set DATABASE_URL.
    return os.environ["DATABASE_URL"]


@pytest.fixture(scope="session", autouse=True)
def migrate_db(database_url: str) -> None:
    # Make Alembic use the env-provided DB.
    env = {**os.environ, "DATABASE_URL": database_url}
    subprocess.run(["alembic", "upgrade", "head"], check=True, env=env)


@pytest.fixture(autouse=True)
def clean_loans_table(database_url: str) -> None:
    # Keep tests independent.
    from sqlalchemy import create_engine

    engine = create_engine(database_url, future=True)
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE loans RESTART IDENTITY CASCADE"))
