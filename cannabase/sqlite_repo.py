from __future__ import annotations

import datetime as dt
import sqlite3
from typing import Iterable, Optional

from .models import (
    Plant,
    PlantOriginType,
    PlantStatus,
    Strain,
    StrainType,
    utcnow,
)
from .repositories import PlantRepository, StrainRepository


def _parse_date(value: Optional[str]) -> Optional[dt.date]:
    """Parse an ISO date string into a date, returning None when empty."""
    if value is None:
        return None
    return dt.date.fromisoformat(value)


def _parse_datetime(value: str) -> dt.datetime:
    """Parse an ISO datetime string into a datetime."""
    return dt.datetime.fromisoformat(value)


def _date_or_none(value: Optional[dt.date]) -> Optional[str]:
    """Convert an optional date to an ISO string."""
    return value.isoformat() if value is not None else None


def _datetime_text(value: dt.datetime) -> str:
    """Convert a datetime to an ISO-8601 string."""
    return value.isoformat(timespec="seconds")


class SQLiteStrainRepository(StrainRepository):
    """SQLite-backed implementation of the strain repository."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def get_by_id(self, strain_id: int) -> Optional[Strain]:
        row = self._conn.execute(
            "SELECT * FROM strains WHERE id = ?", (strain_id,)
        ).fetchone()
        if row is None:
            return None
        return self._row_to_strain(row)

    def get_by_name(self, name: str) -> Optional[Strain]:
        row = self._conn.execute(
            "SELECT * FROM strains WHERE lower(name) = lower(?)",
            (name,),
        ).fetchone()
        if row is None:
            return None
        return self._row_to_strain(row)

    def add(self, strain: Strain) -> Strain:
        now = strain.created_at or utcnow()
        cur = self._conn.execute(
            """
            INSERT INTO strains (
                name, breeder, genetics, flower_time_days_min,
                flower_time_days_max, strain_type, notes, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                strain.name,
                strain.breeder,
                strain.genetics,
                strain.flowertime_days_min
                if hasattr(strain, "flowertime_days_min")
                else strain.flower_time_days_min,
                strain.flowertime_days_max
                if hasattr(strain, "flowertime_days_max")
                else strain.flower_time_days_max,
                strain.strain_type.value,
                strain.notes,
                _datetime_text(now),
            ),
        )
        strain.id = cur.lastrowid
        strain.created_at = now
        self._conn.commit()
        return strain

    def update(self, strain: Strain) -> Strain:
        if strain.id is None:
            raise ValueError("Cannot update strain without id")
        self._conn.execute(
            """
            UPDATE strains
            SET name = ?, breeder = ?, genetics = ?,
                flower_time_days_min = ?, flower_time_days_max = ?,
                strain_type = ?, notes = ?
            WHERE id = ?
            """,
            (
                strain.name,
                strain.breeder,
                strain.genetics,
                strain.flower_time_days_min,
                strain.flower_time_days_max,
                strain.strain_type.value,
                strain.notes,
                strain.id,
            ),
        )
        self._conn.commit()
        return strain

    def list_all(self) -> Iterable[Strain]:
        rows = self._conn.execute(
            "SELECT * FROM strains ORDER BY name"
        ).fetchall()
        return [self._row_to_strain(r) for r in rows]

    def _row_to_strain(self, row: sqlite3.Row) -> Strain:
        return Strain(
            id=row["id"],
            name=row["name"],
            breeder=row["breeder"],
            genetics=row["genetics"],
            flower_time_days_min=row["flower_time_days_min"],
            flower_time_days_max=row["flower_time_days_max"],
            strain_type=StrainType(row["strain_type"]),
            notes=row["notes"] or "",
            created_at=_parse_datetime(row["created_at"]),
        )


class SQLitePlantRepository(PlantRepository):
    """SQLite-backed implementation of the plant repository."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def get_by_id(self, plant_id: int) -> Optional[Plant]:
        row = self._conn.execute(
            "SELECT * FROM plants WHERE id = ?", (plant_id,)
        ).fetchone()
        if row is None:
            return None
        return self._row_to_plant(row)

    def get_by_label(self, label: str) -> Optional[Plant]:
        row = self._conn.execute(
            "SELECT * FROM plants WHERE label = ?", (label,)
        ).fetchone()
        if row is None:
            return None
        return self._row_to_plant(row)

    def add(self, plant: Plant) -> Plant:
        now = utcnow()
        cur = self._conn.execute(
            """
            INSERT INTO plants (
                strain_id, label, planted_at, status, origin_type,
                origin_plant_id, phenotype_code, batch_id, room, position,
                medium, container_size_liters, lighting_profile,
                veg_started_at, flower_started_at, harvested_at, culled_at,
                wet_weight_g, dry_weight_g, notes, notes_smoke_report,
                created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                plant.strain_id,
                plant.label,
                plant.planted_at.isoformat(),
                plant.status.value,
                plant.origin_type.value,
                plant.origin_plant_id,
                plant.phenotype_code,
                plant.batch_id,
                plant.room,
                plant.position,
                plant.medium,
                plant.container_size_liters,
                plant.lighting_profile,
                _date_or_none(plant.veg_started_at),
                _date_or_none(plant.flower_started_at),
                _date_or_none(plant.harvested_at),
                _date_or_none(plant.culled_at),
                plant.wet_weight_g,
                plant.dry_weight_g,
                plant.notes,
                plant.notes_smoke_report,
                _datetime_text(now),
                _datetime_text(now),
            ),
        )
        plant.id = cur.lastrowid
        plant.created_at = now
        plant.updated_at = now
        self._conn.commit()
        return plant

    def update(self, plant: Plant) -> Plant:
        if plant.id is None:
            raise ValueError("Cannot update plant without id")

        now = utcnow()
        self._conn.execute(
            """
            UPDATE plants
            SET strain_id = ?, label = ?, planted_at = ?, status = ?,
                origin_type = ?, origin_plant_id = ?, phenotype_code = ?,
                batch_id = ?, room = ?, position = ?, medium = ?,
                container_size_liters = ?, lighting_profile = ?,
                veg_started_at = ?, flower_started_at = ?, harvested_at = ?,
                culled_at = ?, wet_weight_g = ?, dry_weight_g = ?, notes = ?,
                notes_smoke_report = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                plant.strain_id,
                plant.label,
                plant.planted_at.isoformat(),
                plant.status.value,
                plant.origin_type.value,
                plant.origin_plant_id,
                plant.phenotype_code,
                plant.batch_id,
                plant.room,
                plant.position,
                plant.medium,
                plant.container_size_liters,
                plant.lighting_profile,
                _date_or_none(plant.veg_started_at),
                _date_or_none(plant.flower_started_at),
                _date_or_none(plant.harvested_at),
                _date_or_none(plant.culled_at),
                plant.wet_weight_g,
                plant.dry_weight_g,
                plant.notes,
                plant.notes_smoke_report,
                _datetime_text(now),
                plant.id,
            ),
        )
        plant.updated_at = now
        self._conn.commit()
        return plant

    def list_all(self) -> Iterable[Plant]:
        rows = self._conn.execute(
            "SELECT * FROM plants ORDER BY created_at"
        ).fetchall()
        return [self._row_to_plant(r) for r in rows]

    def list_by_strain(self, strain_id: int) -> Iterable[Plant]:
        rows = self._conn.execute(
            "SELECT * FROM plants WHERE strain_id = ? ORDER BY created_at",
            (strain_id,),
        ).fetchall()
        return [self._row_to_plant(r) for r in rows]

    def count_for_strain(self, strain_id: int) -> int:
        row = self._conn.execute(
            "SELECT COUNT(*) AS c FROM plants WHERE strain_id = ?",
            (strain_id,),
        ).fetchone()
        return int(row["c"]) if row is not None else 0

    def _row_to_plant(self, row: sqlite3.Row) -> Plant:
        return Plant(
            id=row["id"],
            strain_id=row["strain_id"],
            label=row["label"],
            planted_at=_parse_date(row["planted_at"]),
            status=PlantStatus(row["status"]),
            origin_type=PlantOriginType(row["origin_type"]),
            origin_plant_id=row["origin_plant_id"],
            phenotype_code=row["phenotype_code"],
            batch_id=row["batch_id"],
            room=row["room"],
            position=row["position"],
            medium=row["medium"],
            container_size_liters=row["container_size_liters"],
            lighting_profile=row["lighting_profile"],
            veg_started_at=_parse_date(row["veg_started_at"]),
            flower_started_at=_parse_date(row["flower_started_at"]),
            harvested_at=_parse_date(row["harvested_at"]),
            culled_at=_parse_date(row["culled_at"]),
            wet_weight_g=row["wet_weight_g"],
            dry_weight_g=row["dry_weight_g"],
            notes=row["notes"] or "",
            notes_smoke_report=row["notes_smoke_report"] or "",
            created_at=_parse_datetime(row["created_at"]),
            updated_at=_parse_datetime(row["updated_at"]),
        )
