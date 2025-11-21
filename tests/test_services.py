import datetime as dt

from cannabase.models import PlantOriginType, PlantStatus
from cannabase.services import PlantService


def test_add_plant_creates_strain_and_generates_incrementing_labels(
    plant_service: PlantService,
) -> None:
    """Adding plants should auto-create strains and generate numbered labels."""
    planted_at = dt.date(2025, 4, 20)

    first = plant_service.add_plant(
        strain_name="Blue Dream",
        planted_at=planted_at,
        origin_type=PlantOriginType.SEED,
    )
    second = plant_service.add_plant(
        strain_name="Blue Dream",
        planted_at=planted_at,
        origin_type=PlantOriginType.SEED,
    )

    assert first.id is not None
    assert second.id is not None
    assert first.label == "Blue Dream #1"
    assert second.label == "Blue Dream #2"
    assert first.strain_id == second.strain_id


def test_update_status_flower_sets_flower_started_at(
    plant_service: PlantService,
) -> None:
    """Updating a plant to flower should set flower_started_at and affect days_in_stage."""
    planted_at = dt.date(2025, 4, 1)
    plant = plant_service.add_plant(
        strain_name="Gorilla Glue",
        planted_at=planted_at,
    )

    flip_date = dt.date.today()
    updated = plant_service.update_status(
        plant_id=plant.id,  # type: ignore[arg-type]
        new_status=PlantStatus.FLOWER,
        when=flip_date,
    )

    assert updated is not None
    assert updated.status == PlantStatus.FLOWER
    assert updated.flower_started_at == flip_date
    assert updated.days_in_stage == 0  # same day as flip


def test_update_status_harvest_sets_harvested_at(
    plant_service: PlantService,
) -> None:
    """Updating a plant to harvested should set harvested_at."""
    planted_at = dt.date(2025, 3, 1)
    plant = plant_service.add_plant(
        strain_name="Wedding Cake",
        planted_at=planted_at,
    )

    flip_date = dt.date(2025, 4, 1)
    plant = plant_service.update_status(
        plant_id=plant.id,  # type: ignore[arg-type]
        new_status=PlantStatus.FLOWER,
        when=flip_date,
    )  # type: ignore[assignment]

    harvest_date = dt.date(2025, 5, 10)
    harvested = plant_service.update_status(
        plant_id=plant.id,  # type: ignore[arg-type]
        new_status=PlantStatus.HARVESTED,
        when=harvest_date,
    )

    assert harvested is not None
    assert harvested.status == PlantStatus.HARVESTED
    assert harvested.harvested_at == harvest_date


def test_add_note_appends_timestamped_entries(
    plant_service: PlantService,
) -> None:
    """Notes should be appended with timestamps in a readable log format."""
    planted_at = dt.date(2025, 4, 20)
    plant = plant_service.add_plant(
        strain_name="Blue Dream",
        planted_at=planted_at,
    )

    plant = plant_service.add_note(
        plant_id=plant.id,  # type: ignore[arg-type]
        text="Fed 6.0 pH, 1.8 EC.",
    )  # type: ignore[assignment]
    plant = plant_service.add_note(
        plant_id=plant.id,  # type: ignore[arg-type]
        text="Defoliated lower third.",
    )  # type: ignore[assignment]

    assert plant is not None
    assert "Fed 6.0 pH, 1.8 EC." in plant.notes
    assert "Defoliated lower third." in plant.notes
    assert plant.notes.count("[") >= 2
    assert plant.notes.count("]") >= 2


def test_search_filters_by_strain_status_room_and_active_only(
    plant_service: PlantService,
) -> None:
    """Search should filter plants by strain, room, status and activity."""
    base_date = dt.date(2025, 4, 1)

    plant_service.add_plant(
        strain_name="Blue Dream",
        planted_at=base_date,
        room="Veg Tent",
    )
    bd_flower = plant_service.add_plant(
        strain_name="Blue Dream",
        planted_at=base_date,
        room="Flower Room A",
    )
    plant_service.update_status(
        plant_id=bd_flower.id,  # type: ignore[arg-type]
        new_status=PlantStatus.FLOWER,
        when=base_date,
    )

    plant_service.add_plant(
        strain_name="Gelato",
        planted_at=base_date,
        room="Veg Tent",
    )

    harvested_plant = plant_service.add_plant(
        strain_name="Blue Dream",
        planted_at=base_date,
        room="Veg Tent",
    )
    plant_service.update_status(
        plant_id=harvested_plant.id,  # type: ignore[arg-type]
        new_status=PlantStatus.HARVESTED,
        when=base_date,
    )

    bd_plants = plant_service.search(strain_name="Blue Dream")
    assert len(bd_plants) == 3

    bd_veg_tent = plant_service.search(
        strain_name="Blue Dream",
        room="Veg Tent",
    )
    assert all(p.room == "Veg Tent" for p in bd_veg_tent)

    bd_flowering = plant_service.search(
        strain_name="Blue Dream",
        status=PlantStatus.FLOWER,
    )
    assert len(bd_flowering) == 1
    assert bd_flowering[0].status == PlantStatus.FLOWER

    bd_active = plant_service.search(
        strain_name="Blue Dream",
        active_only=True,
    )
    assert all(p.is_active for p in bd_active)
    assert len(bd_active) == 2
