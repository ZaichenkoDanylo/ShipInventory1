from abc import ABC, abstractmethod
from decimal import Decimal
from ship_inventory.models.resource import Resource


class ICargoService(ABC):

    @abstractmethod
    def add_resource(self, name: str, quantity: Decimal) -> bool:
        pass

    @abstractmethod
    def remove_resource(self, name: str, quantity: Decimal) -> bool:
        pass

    @abstractmethod
    def get_resources(self) -> list[Resource]:
        pass