# Звіт за результатами автоматизованого тестування ShipInventory

- **Дата та час запуску:** 2026-12-16 21:40:05
- **Роль:** Тестувальник (QA Engineer)
- **Загальний статус:** FAILED (виявлено дефекти)
- **Усього тестів:** 18 | **Пройдено:** 14 | **Провалено:** 4 | **Помилок:** 0

---

## Виявлені дефекти (Bug Report)

### BUG-01: Порушення інкапсуляції в CargoService.get_resources()

- **Критичність (Severity):** High
- **Тест:** `__main__.TestCargoService.test_get_resources_prevents_external_mutation`
- **Локація в коді:** `ship_inventory/services/cargo_service.py / cargo_storage.py`
- **Очікувана поведінка:** Зовнішній код не повинен мати змоги змінити кількість ресурсу в обхід валідації CargoService (наприклад, на від'ємне значення).
- **Рекомендація розробнику:** Виправити CargoStorage.get_all() так, щоб поверталися копії Resource замість прямих посилань.
- **Деталі помилки (фактичний результат):**
```text
Traceback (most recent call last):
  File "D:\projects\git_lab\ShipInventory\tests\test_ship_inventory.py", line 206, in test_get_resources_prevents_external_mutation
    self.assertEqual(
AssertionError: Decimal('-500') != Decimal('100') : Зміна об'єкта з get_resources() дозволила обійти валідацію CargoService.
```

### BUG-02: CargoStorage не обрізає пробіли в назвах ресурсів

- **Критичність (Severity):** Medium
- **Тест:** `__main__.TestCargoStorage.test_find_and_remove_trim_whitespace`
- **Локація в коді:** `ship_inventory/storage/cargo_storage.py (find, add, remove)`
- **Очікувана поведінка:** Методи find(), add() та remove() мають нормалізувати ключ через name.strip().casefold(), щоб контракт ICargoStorage працював коректно незалежно від зовнішнього сервісу.
- **Рекомендація розробнику:** Замінити name.casefold() на name.strip().casefold() у методах CargoStorage.find, CargoStorage.add та CargoStorage.remove.
- **Деталі помилки (фактичний результат):**
```text
Traceback (most recent call last):
  File "D:\projects\git_lab\ShipInventory\tests\test_ship_inventory.py", line 107, in test_find_and_remove_trim_whitespace
    self.assertIsNotNone(
AssertionError: unexpectedly None : CargoStorage.find('Fuel') не знайшов ресурс, доданий із пробілами '  Fuel  '.
```

### BUG-03: Порушення інкапсуляції в CargoStorage.get_all()

- **Критичність (Severity):** High
- **Тест:** `__main__.TestCargoStorage.test_get_all_returns_defensive_copies`
- **Локація в коді:** `ship_inventory/storage/cargo_storage.py (get_all)`
- **Очікувана поведінка:** Зміна об'єктів Resource, отриманих із get_all(), не повинна впливати на внутрішній стан сховища.
- **Рекомендація розробнику:** Повертати копії об'єктів: [Resource(name=r.name, quantity=r.quantity) for r in self._resources.values()].
- **Деталі помилки (фактичний результат):**
```text
Traceback (most recent call last):
  File "D:\projects\git_lab\ShipInventory\tests\test_ship_inventory.py", line 119, in test_get_all_returns_defensive_copies
    self.assertEqual(
AssertionError: Decimal('-999') != Decimal('10') : Зовнішня зміна списку з get_all() пошкодила внутрішні дані CargoStorage.
```

### BUG-04: Аварійне завершення консольної програми при Ctrl+C під час введення даних

- **Критичність (Severity):** Medium
- **Тест:** `__main__.TestConsoleInterface.test_main_handles_keyboard_interrupt_inside_add_menu`
- **Локація в коді:** `main.py (main, handle_add, handle_remove)`
- **Очікувана поведінка:** При натисканні Ctrl+C (KeyboardInterrupt) або EOF під час введення назви чи кількості ресурсу програма має коректно вивести повідомлення та завершитися без Traceback.
- **Рекомендація розробнику:** Обгорнути все тіло циклу while True у main() в блок try ... except (EOFError, KeyboardInterrupt).
- **Деталі помилки (фактичний результат):**
```text
Traceback (most recent call last):
  File "D:\projects\git_lab\ShipInventory\tests\test_ship_inventory.py", line 231, in test_main_handles_keyboard_interrupt_inside_add_menu
    app_main.main()
  File "D:\Projects\git_lab\ShipInventory\main.py", line 86, in main
    handle_add(service)
  File "D:\Projects\git_lab\ShipInventory\main.py", line 28, in handle_add
    name = input("Enter resource name: ")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\araya\AppData\Local\Programs\Python\Python311\Lib\unittest\mock.py", line 1124, in __call__
    return self._mock_call(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\araya\AppData\Local\Programs\Python\Python311\Lib\unittest\mock.py", line 1128, in _mock_call
    return self._execute_mock_call(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\araya\AppData\Local\Programs\Python\Python311\Lib\unittest\mock.py", line 1187, in _execute_mock_call
    raise result
KeyboardInterrupt

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "D:\projects\git_lab\ShipInventory\tests\test_ship_inventory.py", line 233, in test_main_handles_keyboard_interrupt_inside_add_menu
    self.fail(
AssertionError: main() аварійно завершилася з необробленим KeyboardInterrupt під час введення даних у меню додавання ресурсу.
```

---

## Успішно пройдені тести

- [x] `__main__.TestCargoService.test_add_existing_resource_accumulates_case_insensitive`
- [x] `__main__.TestCargoService.test_add_invalid_name_rejected`
- [x] `__main__.TestCargoService.test_add_invalid_quantity_rejected`
- [x] `__main__.TestCargoService.test_add_new_resource_and_get_resources`
- [x] `__main__.TestCargoService.test_implements_interface`
- [x] `__main__.TestCargoService.test_remove_exact_quantity_deletes_resource`
- [x] `__main__.TestCargoService.test_remove_more_than_available_fails`
- [x] `__main__.TestCargoService.test_remove_nonexistent_or_invalid_fails`
- [x] `__main__.TestCargoService.test_remove_partial_quantity`
- [x] `__main__.TestCargoStorage.test_add_and_find_case_insensitive`
- [x] `__main__.TestCargoStorage.test_implements_interface`
- [x] `__main__.TestCargoStorage.test_remove_existing_and_nonexistent`
- [x] `__main__.TestConsoleInterface.test_parse_quantity_invalid`
- [x] `__main__.TestConsoleInterface.test_parse_quantity_valid`
