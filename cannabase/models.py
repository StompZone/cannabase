from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


def utcnow() -> dt.datetime:
    """Return a timezone-aware UTC datetime.

    Values are stored as ISO-8601 text in SQLite and keep their UTC
    timezone information. All internal timestamps are in UTC.
    """
    return dt.datetime.now(dt.UTC)


class PlantStatus(str, Enum):
    """Lifecycle status for a plant."""

    VEG = "veg"
    FLOWER = "flower"
    DRYING = "drying"
    CURED = "cured"
    HARVESTED = "harvested"
    DEAD = "dead"


class PlantOriginType(str, Enum):
    """Describes how a plant started."""

    SEED = "seed"
    CLONE = "clone"
    REVEG = "reveg"
    MOTHER = "mother"
    OTHER = "other"


class StrainType(str, Enum):
    """Broad indica/sativa classification."""

    INDICA = "indica"
    SATIVA = "sativa"
    HYBRID = "hybrid"
    UNKNOWN = "unknown"


@dataclass
class Strain:
    """Strain metadata.

    Attributes:
        id: Internal unique identifier. None until persisted.
        name: Display name of the strain, for example "Blue Dream".
        breeder: Breeder or source, if known.
        genetics: Short description of lineage, for example "Blueberry x Haze".
        flower_time_days_min: Typical minimum flower time, in days.
        flower_time_days_max: Typical maximum flower time, in days.
        strain_type: Indica/sativa/hybrid classification.
        notes: Freeform notes about the strain.
        created_at: When this record was first created.
    """

    id: Optional[int]
    name: str
    breeder: Optional[str] = None
    genetics: Optional[str] = None
    flower_time_days_min: Optional[int] = None
    flower_time_days_max: Optional[int] = None
    strain_type: StrainType = StrainType.UNKNOWN
    notes: str = ""
    created_at: dt.datetime = field(default_factory=utcnow)


@dataclass
class Plant:
    """Single plant instance tracked across its lifecycle.

    Attributes:
        id: Internal unique identifier. None until persisted.
        strain_id: Foreign key to the associated strain.
        label: Grower-facing label, for example "Blue Dream #17".
        planted_at: Date this plant was started from seed or clone.
        status: Current lifecycle status.
        origin_type: Origin of the plant, such as seed or clone.
        origin_plant_id: Parent plant id for clones or reveg.
        phenotype_code: Pheno identifier used during hunts.
        batch_id: Logical batch identifier for groups started together.
        room: Room or tent name, for example "Flower A".
        position: Position inside the room, for example "Row 2 / Slot 5".
        medium: Growing medium, such as soil or coco.
        container_size_liters: Pot or container size in liters.
        lighting_profile: Short description of lighting and schedule.
        veg_started_at: Date when vegetative growth really began, if
            different from planted_at.
        flower_started_at: Date when the plant was flipped to flower.
        harvested_at: Date when the plant was harvested.
        culled_at: Date when the plant was culled or discarded.
        wet_weight_g: Wet harvest weight in grams.
        dry_weight_g: Dry trimmed weight in grams.
        notes: Operational notes about the plant.
        notes_smoke_report: Post-harvest smoke report or quality notes.
        created_at: When this record was first created.
        updated_at: When this record was last updated.
    """

    id: Optional[int]
    strain_id: int
    label: str
    planted_at: dt.date
    status: PlantStatus = PlantStatus.VEG
    origin_type: PlantOriginType = PlantOriginType.SEED
    origin_plant_id: Optional[int] = None
    phenotype_code: Optional[str] = None
    batch_id: Optional[str] = None
    room: Optional[str] = None
    position: Optional[str] = None
    medium: Optional[str] = None
    container_size_liters: Optional[float] = None
    lighting_profile: Optional[str] = None
    veg_started_at: Optional[dt.date] = None
    flower_started_at: Optional[dt.date] = None
    harvested_at: Optional[dt.date] = None
    culled_at: Optional[dt.date] = None
    wet_weight_g: Optional[float] = None
    dry_weight_g: Optional[float] = None
    notes: str = ""
    notes_smoke_report: str = ""
    created_at: dt.datetime = field(default_factory=utcnow)
    updated_at: dt.datetime = field(default_factory=utcnow)

    @property
    def age_days(self) -> int:
        """Return total age in days from planted_at until today.

        For harvested plants this still uses the current date; use
        days_in_stage for more specific intervals.
        """
        return (dt.date.today() - self.planted_at).days

    @property
    def days_in_stage(self) -> int:
        """Return number of days spent in the current lifecycle stage.

        For vegetative plants this is days since veg_started_at or
        planted_at. For flowering plants it is based on flower_started_at.
        For harvested plants it is days from flower_started_at until
        harvested_at, when both dates are present.
        """
        today = dt.date.today()

        if self.status == PlantStatus.VEG:
            start = self.veg_started_at or self.planted_at
            return max((today - start).days, 0)

        if self.status == PlantStatus.FLOWER:
            if not self.flower_started_at:
                return 0
            return max((today - self.flower_started_at).days, 0)

        if self.status in {PlantStatus.DRYING, PlantStatus.CURED}:
            if not self.harvested_at:
                return 0
            return max((today - self.harvested_at).days, 0)

        if self.status == PlantStatus.HARVESTED:
            if self.flower_started_at and self.harvested_at:
                return max((self.harvested_at - self.flower_started_at).days, 0)
            return 0

        return 0

    @property
    def is_active(self) -> bool:
        """Return True when the plant is still in play.

        Plants that are harvested or dead are treated as inactive.
        """
        return self.status not in {PlantStatus.HARVESTED, PlantStatus.DEAD}

    def copy_with(
        self,
        **updates: object,
    ) -> "Plant":
        """Return a shallow copy of the plant with the given fields updated.

        The updated_at field is automatically refreshed using UTC.
        """
        fields = self.__dict__.copy()
        fields.update(updates)
        fields["updated_at"] = utcnow()
        return Plant(**fields)  # type: ignore[arg-type]
