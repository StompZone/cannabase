from __future__ import annotations

import datetime as dt
from typing import Iterable, List, Optional

from .models import (
    Plant,
    PlantOriginType,
    PlantStatus,
    Strain,
)
from .repositories import PlantRepository, StrainRepository


class LabelGenerator:
    """Generate human-facing plant labels per strain.

    The default implementation uses an incrementing sequence per strain:
    "Blue Dream #1", "Blue Dream #2", and so on.
    """

    def __init__(self, plant_repo: PlantRepository) -> None:
        self._plant_repo = plant_repo

    def next_label(self, strain: Strain) -> str:
        """Return the next label for a strain."""
        count = self._plant_repo.count_for_strain(strain.id) if strain.id else 0
        return f"{strain.name} #{count + 1}"


class PlantService:
    """High-level plant management operations.

    This service acts as the main entry point for user interfaces such
    as Discord bots, CLIs or web APIs. It hides repository details and
    enforces business rules for plant creation and updates.
    """

    def __init__(
        self,
        strain_repo: StrainRepository,
        plant_repo: PlantRepository,
        label_generator: Optional[LabelGenerator] = None,
    ) -> None:
        self._strain_repo = strain_repo
        self._plant_repo = plant_repo
        self._labels = label_generator or LabelGenerator(plant_repo)

    # ---- Strain helpers -------------------------------------------------

    def get_or_create_strain(self, name: str) -> Strain:
        """Return an existing strain by name or create it if missing."""
        existing = self._strain_repo.get_by_name(name)
        if existing is not None:
            return existing

        strain = Strain(
            id=None,
            name=name,
        )
        return self._strain_repo.add(strain)

    # ---- Plant operations -----------------------------------------------

    def add_plant(
        self,
        *,
        strain_name: str,
        planted_at: dt.date,
        origin_type: PlantOriginType = PlantOriginType.SEED,
        origin_plant_id: Optional[int] = None,
        phenotype_code: Optional[str] = None,
        batch_id: Optional[str] = None,
        room: Optional[str] = None,
        position: Optional[str] = None,
        medium: Optional[str] = None,
        container_size_liters: Optional[float] = None,
        lighting_profile: Optional[str] = None,
        notes: str = "",
    ) -> Plant:
        """Create and persist a new plant.

        The plant is associated with the given strain name and receives a
        generated label such as "Blue Dream #17". The caller gets back
        the fully-populated Plant instance.
        """
        strain = self.get_or_create_strain(strain_name)
        label = self._labels.next_label(strain)

        plant = Plant(
            id=None,
            strain_id=strain.id,  # type: ignore[arg-type]
            label=label,
            planted_at=planted_at,
            status=PlantStatus.VEG,
            origin_type=origin_type,
            origin_plant_id=origin_plant_id,
            phenotype_code=phenotype_code,
            batch_id=batch_id,
            room=room,
            position=position,
            medium=medium,
            container_size_liters=container_size_liters,
            lighting_profile=lighting_profile,
            veg_started_at=planted_at,
            notes=notes,
        )
        return self._plant_repo.add(plant)

    def get_plant(self, plant_id: int) -> Optional[Plant]:
        """Return a plant by id."""
        return self._plant_repo.get_by_id(plant_id)

    def get_plant_by_label(self, label: str) -> Optional[Plant]:
        """Return a plant by label."""
        return self._plant_repo.get_by_label(label)

    def update_status(
        self,
        plant_id: int,
        new_status: PlantStatus,
        when: Optional[dt.date] = None,
    ) -> Optional[Plant]:
        """Update a plant's lifecycle status and relevant dates.

        Args:
            plant_id: Identifier of the plant to update.
            new_status: New lifecycle status.
            when: Date to use for the transition, default is today.

        Returns:
            The updated Plant instance, or None if it does not exist.
        """
        plant = self._plant_repo.get_by_id(plant_id)
        if plant is None:
            return None

        date = when or dt.date.today()
        updates = {"status": new_status}

        if new_status == PlantStatus.VEG and plant.veg_started_at is None:
            updates["veg_started_at"] = date
        elif new_status == PlantStatus.FLOWER:
            updates["flower_started_at"] = date
        elif new_status == PlantStatus.HARVESTED:
            updates["harvested_at"] = date
        elif new_status == PlantStatus.DEAD:
            updates["culled_at"] = date

        updated = plant.copy_with(**updates)
        return self._plant_repo.update(updated)

    def add_note(self, plant_id: int, text: str) -> Optional[Plant]:
        """Append a timestamped note to a plant's notes field.

        Timestamps are stored in UTC with a compact human-readable
        format, for example "2025-11-21 20:45 UTC".
        """
        plant = self._plant_repo.get_by_id(plant_id)
        if plant is None:
            return None

        timestamp = dt.datetime.now(dt.UTC).strftime("%Y-%m-%d %H:%M UTC")
        prefix = f"[{timestamp}] "
        new_notes = plant.notes + "\n" + prefix + text if plant.notes else prefix + text

        updated = plant.copy_with(notes=new_notes)
        return self._plant_repo.update(updated)

    def list_plants(self) -> List[Plant]:
        """Return all plants."""
        return list(self._plant_repo.list_all())

    def list_plants_by_strain(self, strain_name: str) -> List[Plant]:
        """Return all plants for a given strain name."""
        strain = self._strain_repo.get_by_name(strain_name)
        if strain is None or strain.id is None:
            return []
        return list(self._plant_repo.list_by_strain(strain.id))

    def search(
        self,
        *,
        strain_name: Optional[str] = None,
        status: Optional[PlantStatus] = None,
        room: Optional[str] = None,
        active_only: bool = False,
    ) -> List[Plant]:
        """Search plants using simple in-memory filters.

        Args:
            strain_name: Optional strain to match by name.
            status: Optional lifecycle status filter.
            room: Optional room name filter.
            active_only: When True, only active plants are returned.

        Returns:
            A list of plants that satisfy all applied filters.
        """
        plants: Iterable[Plant] = self._plant_repo.list_all()
        results: List[Plant] = []

        target_strain_id: Optional[int] = None
        if strain_name is not None:
            strain = self._strain_repo.get_by_name(strain_name)
            target_strain_id = strain.id if strain is not None else None

        for plant in plants:
            if target_strain_id is not None and plant.strain_id != target_strain_id:
                continue
            if status is not None and plant.status != status:
                continue
            if room is not None and plant.room != room:
                continue
            if active_only and not plant.is_active:
                continue
            results.append(plant)

        return results
