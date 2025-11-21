from __future__ import annotations

import abc
from typing import Generic, Iterable, Optional, TypeVar

from .models import Plant, Strain


T = TypeVar("T")


class Repository(Generic[T], abc.ABC):
    """Base interface for simple repository types.

    Concrete repositories provide persistence for a single entity type.
    """

    @abc.abstractmethod
    def get_by_id(self, entity_id: int) -> Optional[T]:
        """Return an entity by id, or None if it does not exist."""
        raise NotImplementedError

    @abc.abstractmethod
    def add(self, entity: T) -> T:
        """Persist a new entity and return the stored instance."""
        raise NotImplementedError

    @abc.abstractmethod
    def update(self, entity: T) -> T:
        """Persist updates to an existing entity and return the result."""
        raise NotImplementedError

    @abc.abstractmethod
    def list_all(self) -> Iterable[T]:
        """Return all entities managed by this repository."""
        raise NotImplementedError


class StrainRepository(Repository[Strain], abc.ABC):
    """Abstract interface for strain persistence."""

    @abc.abstractmethod
    def get_by_name(self, name: str) -> Optional[Strain]:
        """Return a strain by case-insensitive name, or None when missing."""
        raise NotImplementedError


class PlantRepository(Repository[Plant], abc.ABC):
    """Abstract interface for plant persistence."""

    @abc.abstractmethod
    def get_by_label(self, label: str) -> Optional[Plant]:
        """Return a plant by exact label, or None when missing."""
        raise NotImplementedError

    @abc.abstractmethod
    def list_by_strain(self, strain_id: int) -> Iterable[Plant]:
        """Return all plants for a given strain id."""
        raise NotImplementedError

    @abc.abstractmethod
    def count_for_strain(self, strain_id: int) -> int:
        """Return the number of plants associated with a strain."""
        raise NotImplementedError
