from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import main as app_main
from ship_inventory.interfaces.cargo_service import ICargoService
from ship_inventory.interfaces.cargo_storage import ICargoStorage
from ship_inventory.models.resource import Resource
from ship_inventory.services.cargo_service import CargoService
from ship_inventory.storage.cargo_storage import CargoStorage

BUG_METADATA: dict[str, dict[str, str]] = {
    "test_find_and_remove_trim_whitespace": {
        "title": "CargoStorage не обрізає пробіли в назвах ресурсів",
        "severity": "Medium",
        "location": "ship_inventory/storage/cargo_storage.py (find, add, remove)",
        "expected": (
            "Методи find(), add() та remove() мають нормалізувати ключ через "
            "name.strip().casefold(), щоб контракт ICargoStorage працював "
            "коректно незалежно від зовнішнього сервісу."
        ),
        "recommendation": (
            "Замінити name.casefold() на name.strip().casefold() у методах "
            "CargoStorage.find, CargoStorage.add та CargoStorage.remove."
        ),
    },
    "test_get_all_returns_defensive_copies": {
        "title": "Порушення інкапсуляції в CargoStorage.get_all()",
        "severity": "High",
        "location": "ship_inventory/storage/cargo_storage.py (get_all)",
        "expected": (
            "Зміна об'єктів Resource, отриманих із get_all(), не повинна "
            "впливати на внутрішній стан сховища."
        ),
        "recommendation": (
            "Повертати копії об'єктів: "
            "[Resource(name=r.name, quantity=r.quantity) for r in self._resources.values()]."
        ),
    },
    "test_get_resources_prevents_external_mutation": {
        "title": "Порушення інкапсуляції в CargoService.get_resources()",
        "severity": "High",
        "location": "ship_inventory/services/cargo_service.py / cargo_storage.py",
        "expected": (
            "Зовнішній код не повинен мати змоги змінити кількість ресурсу "
            "в обхід валідації CargoService (наприклад, на від'ємне значення)."
        ),
        "recommendation": (
            "Виправити CargoStorage.get_all() так, щоб поверталися копії "
            "Resource замість прямих посилань."
        ),
    },
    "test_main_handles_keyboard_interrupt_inside_add_menu": {
        "title": "Аварійне завершення консольної програми при Ctrl+C під час введення даних",
        "severity": "Medium",
        "location": "main.py (main, handle_add, handle_remove)",
        "expected": (
            "При натисканні Ctrl+C (KeyboardInterrupt) або EOF під час введення "
            "назви чи кількості ресурсу програма має коректно вивести повідомлення "
            "та завершитися без Traceback."
        ),
        "recommendation": (
            "Обгорнути все тіло циклу while True у main() в блок "
            "try ... except (EOFError, KeyboardInterrupt)."
        ),
    },
}


class TestCargoStorage(unittest.TestCase):
    """Тести реалізації інтерфейсу ICargoStorage."""

    def setUp(self) -> None:
        self.storage = CargoStorage()

    def test_implements_interface(self) -> None:
        self.assertIsInstance(self.storage, ICargoStorage)

    def test_add_and_find_case_insensitive(self) -> None:
        self.storage.add(Resource(name="Fuel", quantity=Decimal("10")))
        found = self.storage.find("fUeL")
        self.assertIsNotNone(found)
        assert found is not None
        self.assertEqual(found.name, "Fuel")
        self.assertEqual(found.quantity, Decimal("10"))

    def test_remove_existing_and_nonexistent(self) -> None:
        self.storage.add(Resource(name="Water", quantity=Decimal("25")))
        self.storage.remove("water")
        self.assertIsNone(self.storage.find("Water"))
        self.storage.remove("NonExistent")

    def test_find_and_remove_trim_whitespace(self) -> None:
        self.storage.add(Resource(name="  Fuel  ", quantity=Decimal("10")))
        found = self.storage.find("Fuel")
        self.assertIsNotNone(
            found,
            "CargoStorage.find('Fuel') не знайшов ресурс, доданий із пробілами '  Fuel  '.",
        )

    def test_get_all_returns_defensive_copies(self) -> None:
        self.storage.add(Resource(name="Fuel", quantity=Decimal("10")))
        items = self.storage.get_all()
        items[0].quantity = Decimal("-999")

        stored = self.storage.find("Fuel")
        assert stored is not None
        self.assertEqual(
            stored.quantity,
            Decimal("10"),
            "Зовнішня зміна списку з get_all() пошкодила внутрішні дані CargoStorage.",
        )


class TestCargoService(unittest.TestCase):
    """Тести бізнес-логіки та реалізації інтерфейсу ICargoService."""

    def setUp(self) -> None:
        self.service = CargoService()

    def test_implements_interface(self) -> None:
        self.assertIsInstance(self.service, ICargoService)

    def test_add_new_resource_and_get_resources(self) -> None:
        result = self.service.add_resource("Oxygen", Decimal("50"))
        self.assertTrue(result)

        resources = self.service.get_resources()
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0].name, "Oxygen")
        self.assertEqual(resources[0].quantity, Decimal("50"))

    def test_add_existing_resource_accumulates_case_insensitive(self) -> None:
        self.assertTrue(self.service.add_resource("Fuel", Decimal("10")))
        self.assertTrue(self.service.add_resource("  fUeL  ", Decimal("5.5")))

        resources = self.service.get_resources()
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0].quantity, Decimal("15.5"))

    def test_add_invalid_name_rejected(self) -> None:
        self.assertFalse(self.service.add_resource("", Decimal("10")))
        self.assertFalse(self.service.add_resource("   ", Decimal("10")))
        self.assertFalse(self.service.add_resource(None, Decimal("10")))  # type: ignore[arg-type]
        self.assertEqual(self.service.get_resources(), [])

    def test_add_invalid_quantity_rejected(self) -> None:
        invalid_values: list[object] = [
            Decimal("0"),
            Decimal("-5"),
            Decimal("NaN"),
            Decimal("Infinity"),
            Decimal("-Infinity"),
            10,
            "10",
        ]
        for value in invalid_values:
            self.assertFalse(
                self.service.add_resource("Fuel", value),  # type: ignore[arg-type]
                f"Очікувалося відхилення некоректної кількості: {value!r}",
            )
        self.assertEqual(self.service.get_resources(), [])

    def test_remove_partial_quantity(self) -> None:
        self.service.add_resource("Food", Decimal("12.5"))
        self.assertTrue(self.service.remove_resource("food", Decimal("4.5")))

        resources = self.service.get_resources()
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0].quantity, Decimal("8.0"))

    def test_remove_exact_quantity_deletes_resource(self) -> None:
        self.service.add_resource("Metal", Decimal("7"))
        self.assertTrue(self.service.remove_resource("Metal", Decimal("7")))
        self.assertEqual(self.service.get_resources(), [])

    def test_remove_more_than_available_fails(self) -> None:
        self.service.add_resource("Fuel", Decimal("10"))
        self.assertFalse(self.service.remove_resource("Fuel", Decimal("15")))

        resources = self.service.get_resources()
        self.assertEqual(resources[0].quantity, Decimal("10"))

    def test_remove_nonexistent_or_invalid_fails(self) -> None:
        self.assertFalse(self.service.remove_resource("Unknown", Decimal("1")))
        self.assertFalse(self.service.remove_resource("   ", Decimal("1")))
        self.assertFalse(self.service.remove_resource("Fuel", Decimal("-1")))

    def test_get_resources_prevents_external_mutation(self) -> None:
        self.service.add_resource("Oxygen", Decimal("100"))
        items = self.service.get_resources()
        items[0].quantity = Decimal("-500")

        current = self.service.get_resources()
        self.assertEqual(
            current[0].quantity,
            Decimal("100"),
            "Зміна об'єкта з get_resources() дозволила обійти валідацію CargoService.",
        )


class TestConsoleInterface(unittest.TestCase):
    """Тести консольного інтерфейсу main.py."""

    def test_parse_quantity_valid(self) -> None:
        self.assertEqual(app_main.parse_quantity("10"), Decimal("10"))
        self.assertEqual(app_main.parse_quantity("  2.75 "), Decimal("2.75"))

    def test_parse_quantity_invalid(self) -> None:
        for raw in ("", "   ", "abc", "0", "-3", "NaN", "Infinity"):
            self.assertIsNone(
                app_main.parse_quantity(raw),
                f"Очікувалося None для некоректного рядка: {raw!r}",
            )

    def test_main_handles_keyboard_interrupt_inside_add_menu(self) -> None:
        with patch("builtins.input", side_effect=["1", KeyboardInterrupt]):
            try:
                with redirect_stdout(io.StringIO()):
                    app_main.main()
            except (KeyboardInterrupt, EOFError) as exc:
                self.fail(
                    f"main() аварійно завершилася з необробленим {type(exc).__name__} "
                    "під час введення даних у меню додавання ресурсу."
                )


class TrackingTestResult(unittest.TextTestResult):
    """Збирає результати тестів для генерації звіту у файл."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        super().__init__(*args, **kwargs)  # type: ignore[arg-type]
        self.passed_tests: list[unittest.TestCase] = []

    def addSuccess(self, test: unittest.TestCase) -> None:
        super().addSuccess(test)
        self.passed_tests.append(test)


def generate_markdown_report(result: TrackingTestResult, report_path: Path) -> None:
    """Формує структурований Markdown-звіт за результатами тестування."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = result.testsRun
    passed = len(result.passed_tests)
    failed = len(result.failures)
    errors = len(result.errors)
    status = "PASSED" if result.wasSuccessful() else "FAILED (виявлено дефекти)"

    lines: list[str] = [
        "# Звіт за результатами автоматизованого тестування ShipInventory",
        "",
        f"- **Дата та час запуску:** {timestamp}",
        "- **Роль:** Тестувальник (QA Engineer)",
        f"- **Загальний статус:** {status}",
        f"- **Усього тестів:** {total} | **Пройдено:** {passed} | **Провалено:** {failed} | **Помилок:** {errors}",
        "",
        "---",
        "",
        "## Виявлені дефекти (Bug Report)",
        "",
    ]

    issues = [*result.failures, *result.errors]
    if not issues:
        lines.append("Дефектів не виявлено — усі тести пройшли успішно.")
    else:
        for idx, (test, traceback_text) in enumerate(issues, start=1):
            method_name = getattr(test, "_testMethodName", str(test))
            meta = BUG_METADATA.get(method_name, {})
            title = meta.get("title", f"Провалений тест: {method_name}")
            severity = meta.get("severity", "Medium")
            location = meta.get("location", "Не вказано")
            expected = meta.get("expected", "Тест має проходити без помилок.")
            recommendation = meta.get("recommendation", "Перевірити реалізацію за логом тесту.")

            lines.extend(
                [
                    f"### BUG-{idx:02d}: {title}",
                    "",
                    f"- **Критичність (Severity):** {severity}",
                    f"- **Тест:** `{test.id()}`",
                    f"- **Локація в коді:** `{location}`",
                    f"- **Очікувана поведінка:** {expected}",
                    f"- **Рекомендація розробнику:** {recommendation}",
                    "- **Деталі помилки (фактичний результат):**",
                    "```text",
                    traceback_text.strip(),
                    "```",
                    "",
                ]
            )

    lines.extend(["---", "", "## Успішно пройдені тести", ""])
    for test in result.passed_tests:
        lines.append(f"- [x] `{test.id()}`")
    lines.append("")

    report_path.write_text("\n".join(lines), encoding="utf-8")


def run_tests_with_report() -> int:
    """Запускає всі тести, виводить результат у консоль і зберігає test_report.md."""
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(
        verbosity=2,
        resultclass=TrackingTestResult,
    )
    result = runner.run(suite)
    assert isinstance(result, TrackingTestResult)

    report_path = PROJECT_ROOT / "test_report.md"
    generate_markdown_report(result, report_path)
    print(f"\nЗвіт про помилки збережено у файл: {report_path}")

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(run_tests_with_report())
