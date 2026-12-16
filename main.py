from decimal import Decimal, InvalidOperation

from ship_inventory.services.cargo_service import CargoService


def parse_quantity(raw_value: str) -> Decimal | None:
    """Перетворює введений рядок у скінченне додатне число Decimal."""
    try:
        quantity = Decimal(raw_value.strip())
    except InvalidOperation:
        return None

    if not quantity.is_finite() or quantity <= Decimal("0"):
        return None

    return quantity


def print_menu() -> None:
    print("\n=== ShipInventory ===")
    print("1. Add resource")
    print("2. Remove resource")
    print("3. Show inventory")
    print("0. Exit")


def handle_add(service: CargoService) -> None:
    name = input("Enter resource name: ")
    if not name.strip():
        print("Error: Resource name cannot be empty.")
        return

    raw_qty = input("Enter quantity: ")
    quantity = parse_quantity(raw_qty)
    if quantity is None:
        print("Error: Quantity must be a positive finite number.")
        return

    if service.add_resource(name, quantity):
        print(f"Added {quantity} of '{name.strip()}'.")
    else:
        print("Error: Failed to add resource.")


def handle_remove(service: CargoService) -> None:
    name = input("Enter resource name: ")
    if not name.strip():
        print("Error: Resource name cannot be empty.")
        return

    raw_qty = input("Enter quantity to remove: ")
    quantity = parse_quantity(raw_qty)
    if quantity is None:
        print("Error: Quantity must be a positive finite number.")
        return

    if service.remove_resource(name, quantity):
        print(f"Removed {quantity} of '{name.strip()}'.")
    else:
        print("Error: Resource not found or insufficient quantity.")


def handle_show(service: CargoService) -> None:
    resources = service.get_resources()
    if not resources:
        print("Inventory is empty.")
        return

    print("\nCurrent inventory:")
    for item in resources:
        print(f"- {item.name}: {item.quantity}")


def main() -> None:
    service = CargoService()

    while True:
        print_menu()
        try:
            choice = input("Select an option: ").strip()

            if choice == "1":
                handle_add(service)
            elif choice == "2":
                handle_remove(service)
            elif choice == "3":
                handle_show(service)
            elif choice == "0":
                print("Goodbye!")
                break
            else:
                print("Error: Invalid menu option. Please choose 1, 2, 3, or 0.")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            break


if __name__ == "__main__":
    main()