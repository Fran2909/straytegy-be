import os
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql as pezzi_di_sql

NOME_DB_TEST = "straytegy_test"
os.environ["DATABASE_URL"] = f"postgresql+psycopg:///{NOME_DB_TEST}"
os.environ.setdefault("JWT_SECRET", "chiave-segreta-solo-per-i-test-almeno-32-caratteri")

from app.main import app  # noqa: E402 (l'import sta dopo la riga sopra, di proposito)

SCHEMA = Path(__file__).parent.parent / "app" / "db" / "schema.sql"


@pytest.fixture(scope="session", autouse=True)
def database_dei_test():
    """Una volta sola: se il database dei test non c'è, lo crea."""
    with psycopg.connect(dbname="postgres", autocommit=True) as conn:
        esiste = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (NOME_DB_TEST,),
        ).fetchone()
        if esiste is None:
            conn.execute(
                pezzi_di_sql.SQL("CREATE DATABASE {}").format(
                    pezzi_di_sql.Identifier(NOME_DB_TEST)
                )
            )


@pytest.fixture(autouse=True)
def tabelle_come_nuove(database_dei_test):
    """Prima di ogni test: le tabelle si buttano e si rifanno da app/db/schema.sql."""
    with psycopg.connect(dbname=NOME_DB_TEST) as conn:
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
        conn.execute(SCHEMA.read_text(encoding="utf-8"))


@pytest.fixture
def client():
    return TestClient(app)