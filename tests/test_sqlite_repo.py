import datetime as dt

from cannabase.models import Plant, PlantOriginType, PlantStatus, Strain, StrainType
from cannabase.sqlite_repo import SQLitePlantRepository, SQLiteStrainRepository


def test_sqlite_strain_repo_roundtrip(
    strain_repo: SQLiteStrainRepository,
) -> None:
    """Strain repository should support add, get_by_id and get_by_name."""
    strain = Strain(
        id=None,
        name="Blue Dream",
        breeder="Some Breeder",
        genetics="Blueberry x Haze",
        flower_time_days_min=56,
        flower_time_days_max=63,
        strain_type=StrainType.HYBRID,
        notes="Classic daytime strain.",
    )

    stored = strain_repo.add(strain)
    assert stored.id is not None

    by_id = strain_repo.get_by_id(stored.id)
    assert by_id is not None
    assert by_id.name == "Blue Dream"

    by_name = strain_repo.get_by_name("blue dream")
    assert by_name is not None
    assert by_name.id == stored.id


def test_sqlite_plant_repo_roundtrip(
    strain_repo: SQLiteStrainRepository,
    plant_repo: SQLitePlantRepository,
) -> None:
    """Plant repository should support add, get_by_id and get_by_label."""
    strain = strain_repo.add(
        Strain(
            id=None,
            name="Gorilla Glue",
        )
    )

    planted_at = dt.date(2025, 4, 20)
    plant = Plant(
        id=None,
        strain_id=strain.id,  # type: ignore[arg-type]
        label="Gorilla Glue #1",
        planted_at=planted_at,
        status=PlantStatus.VEG,
        origin_type=PlantOriginType.SEED,
    )

    stored = plant_repo.add(plant)
    assert stored.id is not None

    by_id = plant_repo.get_by_id(stored.id)
    assert by_id is not None
    assert by_id.label == "Gorilla Glue #1"

    by_label = plant_repo.get_by_label("Gorilla Glue #1")
    assert by_label is not None
    assert by_label.id == stored.id

    # count_for_strain should reflect exactly one plant.
    count = plant_repo.count_for_strain(strain.id)  # type: ignore[arg-type]
    assert count == 1
