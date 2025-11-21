import sqlite3
from pathlib import Path
import pytest

from cannabase.db import init_schema
from cannabase.sqlite_repo import SQLitePlantRepository, SQLiteStrainRepository
from cannabase.services import PlantService


@pytest.fixture
def sqlite_conn(tmp_path: Path) -> sqlite3.Connection:
    """Provide a fresh SQLite database for each test.

    The database is created on disk under pytest's temporary directory
    to keep behavior close to production while remaining isolated.
    """
    db_file = tmp_path / "test_cannabase.db"
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    init_schema(conn)
    yield conn
    conn.close()


@pytest.fixture
def strain_repo(sqlite_conn: sqlite3.Connection) -> SQLiteStrainRepository:
    """Concrete strain repository backed by SQLite."""
    return SQLiteStrainRepository(sqlite_conn)


@pytest.fixture
def plant_repo(sqlite_conn: sqlite3.Connection) -> SQLitePlantRepository:
    """Concrete plant repository backed by SQLite."""
    return SQLitePlantRepository(sqlite_conn)


@pytest.fixture
def plant_service(
    strain_repo: SQLiteStrainRepository,
    plant_repo: SQLitePlantRepository,
) -> PlantService:
    """High-level plant service wired to SQLite-backed repositories."""
    return PlantService(strain_repo=strain_repo, plant_repo=plant_repo)
