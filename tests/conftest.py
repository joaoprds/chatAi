"""Keep test configuration independent of the developer's .env."""
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

# Set before application imports. Accidental use of the default engine must fail.
os.environ.update(
    DATABASE_URL="postgresql+psycopg://invalid@127.0.0.1:1/unused",
    OPENAI_API_KEY="synthetic-test-key",
    OPENAI_MODEL="synthetic-model",
    ASSISTANT_PROMPT_VERSION="v1",
    LANGSMITH_TRACING="false",
    LANGCHAIN_TRACING_V2="false",
)

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "pgvector/pgvector@sha256:ac08538c6f8b9904c33c8224c5e5706dbe760aca29db1d096972b4052c22a75d"


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True).strip()


@pytest.fixture(scope="session")
def postgres():
    password = secrets.token_hex(16)
    container = docker(
        "run", "--rm", "-d", "-p", "127.0.0.1::5432",
        "-e", f"POSTGRES_PASSWORD={password}", IMAGE,
    )
    try:
        port = docker("port", container, "5432/tcp").split(":")[-1]
        url = f"postgresql+psycopg://postgres:{password}@127.0.0.1:{port}/postgres"
        engine = create_engine(url)
        try:
            for attempt in range(60):
                try:
                    with engine.connect() as conn:
                        print("PostgreSQL", conn.scalar(text("SHOW server_version")))
                    break
                except OperationalError:
                    if attempt == 59:
                        raise
                    time.sleep(0.5)

            env = dict(os.environ, DATABASE_URL=url)
            for args in (("alembic", "upgrade", "head"), ("app.ai.checkpoint",),
                         ("alembic", "current"), ("alembic", "check")):
                subprocess.run([sys.executable, "-m", *args], cwd=ROOT, env=env, check=True)
            yield engine
        finally:
            engine.dispose()
    finally:
        docker("rm", "-f", container)


@pytest.fixture
def db_session(postgres, monkeypatch):
    from app.core.config import settings

    # The checkpoint saver opens a separate connection to the disposable database.
    monkeypatch.setattr(settings, "database_url", postgres.url.render_as_string(hide_password=False))
    with postgres.connect() as conn:
        transaction = conn.begin()
        try:
            # Application commits release savepoints. The outer rollback removes test data.
            with Session(conn, expire_on_commit=False, autoflush=False,
                         join_transaction_mode="create_savepoint") as session:
                yield session
        finally:
            transaction.rollback()


@pytest.fixture
def inventory(db_session):
    from app.models import Company, Customer, Order, OrderItem, Product

    db_session.add_all([
        Company(id=1, name="Loja A", document="TEST-A"),
        Company(id=2, name="Loja B", document="TEST-B"),
    ])
    db_session.flush()
    db_session.add_all([
        Customer(id=1, company_id=1, name="Cliente teste", email="teste@example.invalid"),
        Product(id=1, company_id=1, sku="PROD-001", name="Caderno", price=12.50, stock_quantity=100),
    ])
    db_session.flush()
    db_session.add(Order(
        company_id=1, customer_id=1, total_amount=25,
        items=[OrderItem(product_id=1, quantity=2, unit_price=12.50, line_total=25)],
    ))
    db_session.commit()
    db_session.expire_all()
    return db_session
