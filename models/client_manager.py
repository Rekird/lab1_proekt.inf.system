class ClientManager:
    """Единая точка входа (Фасад).
    Автоматически определяет тип хранилища при вызове open().
    Делегирует все вызовы конкретному хранилищу (JSON, YAML или БД).
    """

    def __init__(self, source=None):
        self._storage = None
        if source is not None:
            self.open(source)

    def open(self, source):
        if isinstance(source, str):
            if source.lower().endswith(".json"):
                from models.client_rep_json import Client_rep_json
                self._storage = Client_rep_json(source)
            elif source.lower().endswith((".yaml", ".yml")):
                from models.client_rep_yaml import Client_rep_yaml
                self._storage = Client_rep_yaml(source)
            else:
                raise ValueError(
                    f"Не удалось определить тип файла по расширению: {source}. "
                    "Ожидается .json, .yaml или .yml"
                )
        elif isinstance(source, dict):
            from models.client_rep_db import Client_rep_DB
            from models.client_rep_adapter import Client_rep_DB_Adapter
            db = Client_rep_DB(source)
            self._storage = Client_rep_DB_Adapter(db)
        else:
            raise TypeError(
                "Источник должен быть строкой (путь к файлу) или словарём (конфиг БД)"
            )
        return self

    def _check(self):
        """Проверяет, что хранилище подключено, и возвращает его."""
        if not self._storage:
            raise RuntimeError("Хранилище не подключено! Вызовите метод open().")
        return self._storage

    def get_k_n_short_list(self, k, n):
        return self._check().get_k_n_short_list(k, n)

    def get_all(self):
        return self._check().get_all()

    def get_by_id(self, client_id):
        return self._check().get_by_id(client_id)

    def add(self, client):
        storage = self._check()
        # Проверка уникальности паспорта
        for c in storage.get_all():
            if c.passport_data == client.passport_data:
                raise ValueError(f"Клиент с паспортом {client.passport_data} уже существует!")
        return storage.add(client)

    def update(self, client_id, new_client):
        storage = self._check()
        # Проверка уникальности паспорта (кроме текущего клиента)
        for c in storage.get_all():
            if c.passport_data == new_client.passport_data and c.client_id != client_id:
                raise ValueError(
                    f"Паспорт {new_client.passport_data} уже принадлежит другому клиенту (ID {c.client_id})!"
                )
        return storage.update(client_id, new_client)

    def delete(self, client_id):
        return self._check().delete(client_id)

    def get_count(self):
        return self._check().get_count()

    # SQL-операции (только для БД)

    def get_page_short(self, k, n, where_sql="", where_params=(), order_sql=""):
        storage = self._check()
        if not hasattr(storage, "get_page_short"):
            raise RuntimeError(
                "Текущее хранилище не поддерживает SQL-фильтрацию (get_page_short). "
                "Используйте файловый декоратор ClientRepositoryFilterSortDecorator."
            )
        return storage.get_page_short(k, n, where_sql, where_params, order_sql)

    def get_filtered_count(self, where_sql="", where_params=()):
        storage = self._check()
        if not hasattr(storage, "get_filtered_count"):
            raise RuntimeError(
                "Текущее хранилище не поддерживает SQL-фильтрацию (get_filtered_count)."
            )
        return storage.get_filtered_count(where_sql, where_params)
