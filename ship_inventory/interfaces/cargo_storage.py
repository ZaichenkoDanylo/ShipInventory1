from abc import ABC, abstractmethod
from ship_inventory.models.resource import Resource


class ICargoStorage(ABC):

    @abstractmethod
    def find(self, name: str) -> Resource | None:
        pass

    @abstractmethod
    def add(self, resource: Resource) -> None:
        pass

    @abstractmethod
    def remove(self, name: str) -> None:
        pass

    @abstractmethod
    def get_all(self) -> list[Resource]:
        pass