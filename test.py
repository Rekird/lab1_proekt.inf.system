import os
from models.client import Client, ClientMapper
from models.client_manager import ClientManager
from models.client_rep_decorator import (
    ClientRepositoryDBSortFilterDecorator,
    ClientRepositoryFilterSortDecorator,
)


def test_client():
    print("=== 1. ТЕСТ КЛАССА CLIENT ===")

    # Создание разными способами
    c1 = Client(1, "Иванов", "Иван", "1111 222222", "9001112233")
    c2 = Client(
        '{"client_id": 2, "last_name": "Петров", "first_name": "Петр", '
        '"passport_data": "3333 444444", "phone_number": "9009998877"}'
    )
    c3 = Client("3, Сидоров, Алексей, 1111 222222, 9005554433")

    print(f"  Из аргументов: {c1}")
    print(f"  Из JSON:       {c2}")
    print(f"  Из CSV:        {c3}")

    # Проверка равенства (по паспорту)
    assert c1 == c3, "Иванов и Сидоров должны быть равны (одинаковый паспорт)"
    assert c1 != c2
    print("  Сравнение и хэширование: OK")

    # Проверка валидации
    try:
        Client(1, "", "Иван", "1234 567890", "9001112233")
        raise AssertionError("Пустая фамилия должна вызывать ошибку")
    except ValueError:
        print("  Валидация (пустая фамилия): OK")

    print("  Краткая версия:", ClientMapper.short_version(c1))
    print()


def test_crud(manager: ClientManager, storage_name: str):
    print(f"=== 2. ТЕСТ CRUD (Хранилище: {storage_name}) ===")
    start_count = manager.get_count()

    # CREATE
    c1 = Client(1, "Смирнов", "Алексей", "1234 567890", "9990001122")
    c2 = Client(1, "Кузнецова", "Анна", "0987 654321", "9992223344")
    manager.add(c1)
    manager.add(c2)
    print(f"  Добавлено 2 клиента. Всего: {manager.get_count()}")

    # READ
    found = manager.get_by_id(c1.client_id)
    assert found.last_name == "Смирнов"
    print(f"  Поиск по ID {c1.client_id}: {found.last_name}")

    # UPDATE
    updated = Client(c1.client_id, "Смирнов-Новый", "Алексей", "1234 567890", "9990001122")
    manager.update(c1.client_id, updated)
    assert manager.get_by_id(c1.client_id).last_name == "Смирнов-Новый"
    print(f"  После обновления: {manager.get_by_id(c1.client_id).last_name}")

    # GET PAGE (k=2, n=1)
    page = manager.get_k_n_short_list(2, 1)
    print(f"  Страница 1 (k=2, n=1): {[str(x) for x in page]}")

    # DELETE
    manager.delete(c2.client_id)
    assert manager.get_count() == start_count + 1
    print(f"  Удалён клиент ID {c2.client_id}. Всего: {manager.get_count()}\n")


def test_file_decorator(manager: ClientManager):
    print("=== 3. ТЕСТ ФАЙЛОВОГО ДЕКОРАТОРА ===")
    d = ClientRepositoryFilterSortDecorator(manager)

    # Сортировка в памяти
    page = d.get_k_n_short_list(2, 1, sort_by="last_name")
    print(f"  Сортировка по фамилии: {[str(x) for x in page]}")

    # Ошибка при неверном поле
    try:
        d.get_count(sort_by="unknown_field")
        raise AssertionError("Должно быть ValueError")
    except ValueError:
        print("  Неверное поле сортировки: ValueError (ожидаемо)\n")


def test_db_decorator(manager: ClientManager):
    print("=== 4. ТЕСТ SQL-ДЕКОРАТОРА (БД) ===")
    d = ClientRepositoryDBSortFilterDecorator(manager)

    # Сортировка через SQL (ORDER BY)
    page = d.get_k_n_short_list(2, 1, sort_by="last_name")
    print(f"  SQL: ORDER BY last_name ASC -> {[str(x) for x in page]}")

    # Фильтрация через SQL (WHERE)
    filtered = d.get_k_n_short_list(5, 1, filter_by={"last_name": "Смирнов-Новый"})
    print(f"  SQL: WHERE last_name='Смирнов-Новый' -> найдено {len(filtered)}")

    # Ошибки
    try:
        d.get_count(filter_by={"unknown": "x"})
        raise AssertionError("Должно быть ValueError")
    except ValueError:
        print("  Неверное поле фильтра: ValueError (ожидаемо)\n")


def demo_transfer():
    print("=== 5. ДЕМОНСТРАЦИЯ: ЧТЕНИЕ ИЗ YAML, ЗАПИСЬ В JSON (БЕЗ ПОДНЯТИЯ БД) ===")

    # Создаём пустой менеджер
    manager = ClientManager()

    # 1. Читаем из YAML (определяется автоматически по .yaml)
    manager.open("test_data.yaml")
    clients = manager.get_all()
    print(f"  Прочитано из YAML: {len(clients)} клиентов")

    # 2. Переключаемся на JSON (определяется по .json)
    if os.path.exists("export.json"):
        os.remove("export.json")
    manager.open("export.json")
    for c in clients:
        manager.add(c)
    print(f"  Записано в JSON: {manager.get_count()} клиентов")
    print("  БД не была инициализирована (соединение не открывалось)!\n")


if __name__ == "__main__":
    # 1. Тест доменной модели
    test_client()

    # 2. Тест JSON через ClientManager
    if os.path.exists("test_data.json"):
        os.remove("test_data.json")
    manager = ClientManager("test_data.json")
    test_crud(manager, "JSON")
    test_file_decorator(manager)

    # 3. Тест YAML через ClientManager
    if os.path.exists("test_data.yaml"):
        os.remove("test_data.yaml")
    manager.open("test_data.yaml")
    test_crud(manager, "YAML")
    test_file_decorator(manager)

    # 4. Тест БД через ClientManager (только если задан пароль)
    if not os.environ.get("DB_PASSWORD"):
        print("=== 4. ТЕСТ БД ПРОПУЩЕН (нет DB_PASSWORD) ===\n")
    else:
        db_config = {
            "dbname": "Lombard",
            "user": "postgres",
            "password": os.environ["DB_PASSWORD"],
            "host": "localhost",
            "port": "5432",
        }
        manager.open(db_config)

        with manager._storage.adaptee.db_manager.get_connection().cursor() as cur:
            cur.execute("TRUNCATE TABLE clients RESTART IDENTITY;")

        test_crud(manager, "PostgreSQL")
        test_db_decorator(manager)

    # 5. Демонстрация переноса данных
    demo_transfer()

    print("ВСЕ ПРОВЕРКИ И ДЕМОНСТРАЦИЯ ПРОЙДЕНЫ!")
