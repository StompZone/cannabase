import datetime as dt

from cannabase.models import (
    Plant,
    PlantOriginType,
    PlantStatus,
)


def test_plant_age_days_uses_planted_at() -> None:
    """age_days should match today's date minus planted_at."""
    today = dt.date.today()
    planted_at = today - dt.timedelta(days=10)

    plant = Plant(
        id=None,
        strain_id=1,
        label="Test Plant",
        planted_at=planted_at,
        status=PlantStatus.VEG,
        origin_type=PlantOriginType.SEED,
    )

    assert plant.age_days == 10


def test_plant_days_in_stage_for_veg_uses_veg_started_at_when_present() -> None:
    """days_in_stage should respect veg_started_at for veg plants."""
    today = dt.date.today()
    veg_started = today - dt.timedelta(days=7)
    planted_at = today - dt.timedelta(days=14)

    plant = Plant(
        id=None,
        strain_id=1,
        label="Veg Plant",
        planted_at=planted_at,
        status=PlantStatus.VEG,
        origin_type=PlantOriginType.SEED,
        veg_started_at=veg_started,
    )

    assert plant.days_in_stage == 7


def test_plant_days_in_stage_for_flower_uses_flower_started_at() -> None:
    """days_in_stage should use flower_started_at while in flower."""
    today = dt.date.today()
    flower_started = today - dt.timedelta(days=21)
    planted_at = today - dt.timedelta(days=40)

    plant = Plant(
        id=None,
        strain_id=1,
        label="Flower Plant",
        planted_at=planted_at,
        status=PlantStatus.FLOWER,
        origin_type=PlantOriginType.SEED,
        flower_started_at=flower_started,
    )

    assert plant.days_in_stage == 21


def test_is_active_false_for_harvested_and_dead() -> None:
    """is_active should only be false for harvested and dead plants."""
    today = dt.date.today()

    active_plant = Plant(
        id=None,
        strain_id=1,
        label="Active Plant",
        planted_at=today,
        status=PlantStatus.VEG,
        origin_type=PlantOriginType.SEED,
    )
    harvested_plant = Plant(
        id=None,
        strain_id=1,
        label="Harvested Plant",
        planted_at=today,
        status=PlantStatus.HARVESTED,
        origin_type=PlantOriginType.SEED,
    )
    dead_plant = Plant(
        id=None,
        strain_id=1,
        label="Dead Plant",
        planted_at=today,
        status=PlantStatus.DEAD,
        origin_type=PlantOriginType.SEED,
    )

    assert active_plant.is_active is True
    assert harvested_plant.is_active is False
    assert dead_plant.is_active is False
