from decimal import Decimal

from ship_inventory.interfaces.cargo_service import ICargoService
from ship_inventory.models.resource import Resource
from ship_inventory.storage.cargo_storage import CargoStorage


class CargoService(ICargoService):
    """Бізнес-логіка керування вантажем корабля."""

    def __init__(self) -> None:
        # Створюємо сховище напряму без Dependency Injection (за умовами ЛР №1)
        self._storage = CargoStorage()

    @staticmethod
    def _is_valid_name(name: str) -> bool:
        return isinstance(name, str) and bool(name.strip())

    @staticmethod
    def _is_valid_quantity(quantity: Decimal) -> bool:
        if not isinstance(quantity, Decimal):
            return False
        if not quantity.is_finite():
            return False
        return quantity > Decimal("0")

    def add_resource(self, name: str, quantity: Decimal) -> bool:
        if not self._is_valid_name(name) or not self._is_valid_quantity(quantity):
            return False

        clean_name = name.strip()
        existing = self._storage.find(clean_name)

        if existing is not None:
            existing.quantity += quantity
        else:
            self._storage.add(Resource(name=clean_name, quantity=quantity))

        return True

    def remove_resource(self, name: str, quantity: Decimal) -> bool:
        if not self._is_valid_name(name) or not self._is_valid_quantity(quantity):
            return False

        clean_name = name.strip()
        existing = self._storage.find(clean_name)

        if existing is None or quantity > existing.quantity:
            return False

        if quantity == existing.quantity:
            self._storage.remove(clean_name)
        else:
            existing.quantity -= quantity

        return True

    def get_resources(self) -> list[Resource]:
        return self._storage.get_all()