from ship_inventory.interfaces.cargo_storage import ICargoStorage
from ship_inventory.models.resource import Resource


class CargoStorage(ICargoStorage):
    """Зберігає ресурси в оперативній пам'яті."""

    def __init__(self) -> None:

        self._resources: dict[str, Resource] = {}

    def find(self, name: str) -> Resource | None:
        return self._resources.get(name.casefold())

    def add(self, resource: Resource) -> None:
        self._resources[resource.name.casefold()] = resource

    def remove(self, name: str) -> None:
        self._resources.pop(name.casefold(), None)

    def get_all(self) -> list[Resource]:
        return list(self._resources.values())
