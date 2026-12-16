from ship_inventory.interfaces.cargo_storage import ICargoStorage
from ship_inventory.models.resource import Resource


class CargoStorage(ICargoStorage):
    """Зберігає ресурси в оперативній пам'яті."""

    def __init__(self) -> None:
        self._resources: dict[str, Resource] = {}

    @staticmethod
    def _normalize_key(name: str) -> str:
        return name.strip().casefold()

    def find(self, name: str) -> Resource | None:
        return self._resources.get(self._normalize_key(name))

    def add(self, resource: Resource) -> None:
        self._resources[self._normalize_key(resource.name)] = resource

    def remove(self, name: str) -> None:
        self._resources.pop(self._normalize_key(name), None)

    def get_all(self) -> list[Resource]:
        return [
            Resource(name=item.name, quantity=item.quantity)
            for item in self._resources.values()
        ]
