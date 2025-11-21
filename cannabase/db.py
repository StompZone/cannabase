from __future__ import annotations

import sqlite3
from pathlib import Path


def connect(db_path: str | Path) -> sqlite3.Connection:
    """Create a SQLite connection configured for row access.

    The caller should ensure init_schema has been called at least once
    before using repositories with this connection.
    """
    path = str(db_path)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    """Create base tables if they do not already exist.

    This is intentionally simple and suitable for first revisions or
    small deployments. For complex changes use a migration tool.
    """
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS strains (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            breeder TEXT,
            genetics TEXT,
            flower_time_days_min INTEGER,
            flower_time_days_max INTEGER,
            strain_type TEXT NOT NULL,
            notes TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS plants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strain_id INTEGER NOT NULL REFERENCES strains(id),
            label TEXT NOT NULL,
            planted_at TEXT NOT NULL,
            status TEXT NOT NULL,
            origin_type TEXT NOT NULL,
            origin_plant_id INTEGER,
            phenotype_code TEXT,
            batch_id TEXT,
            room TEXT,
            position TEXT,
            medium TEXT,
            container_size_liters REAL,
            lighting_profile TEXT,
            veg_started_at TEXT,
            flower_started_at TEXT,
            harvested_at TEXT,
            culled_at TEXT,
            wet_weight_g REAL,
            dry_weight_g REAL,
            notes TEXT NOT NULL DEFAULT '',
            notes_smoke_report TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_plants_strain
            ON plants(strain_id);

        CREATE INDEX IF NOT EXISTS idx_plants_label
            ON plants(label);
        """
    )
    conn.commit()
