from abc import ABC, abstractmethod
from models.client import Client, ClientMapper


class ClientRepositoryBase(ABC):
    """Абстрактный CRUD-интерфейс репозитория клиентов."""

    @abstractmethod
    def get_all(self) -> list: ...
    @abstractmethod
    def get_by_id(self, client_id: int) -> Client: ...
    @abstractmethod
    def get_k_n_short_list(self, k: int, n: int) -> list: ...
    @abstractmethod
    def add(self, client: Client): ...
    @abstractmethod
    def update(self, client_id: int, new_client: Client): ...
    @abstractmethod
    def delete(self, client_id: int): ...
    @abstractmethod
    def get_count(self) -> int: ...

    @staticmethod
    def _validate_page(k: int, n: int):
        if not isinstance(k, int) or isinstance(k, bool) or k <= 0:
            raise ValueError("Размер страницы k должен быть положительным целым числом.")
        if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
            raise ValueError("Номер страницы n должен быть положительным целым числом.")


class ClientRepositoryInMemory:
    """Логика работы со списком клиентов в памяти (используется через композицию)."""

    def __init__(self):
        self.clients = []

    def read_from_file(self):
        raise NotImplementedError("Метод должен быть реализован в классе-наследнике")

    def write_to_file(self):
        raise NotImplementedError("Метод должен быть реализован в классе-наследнике")

    def get_by_id(self, client_id: int) -> Client:
        for c in self.clients:
            if c.client_id == client_id:
                return c
        raise ValueError(f"Клиент с ID {client_id} не найден.")

    def get_k_n_short_list(self, k: int, n: int) -> list:
        start = (n - 1) * k
        end = start + k
        return [ClientMapper.short_version(c) for c in self.clients[start:end]]

    def add(self, client: Client):
        new_id = max([c.client_id for c in self.clients], default=0) + 1
        client.client_id = new_id
        self.clients.append(client)

    def update(self, client_id: int, new_client: Client):
        for i, c in enumerate(self.clients):
            if c.client_id == client_id:
                new_client.client_id = client_id
                self.clients[i] = new_client
                return
        raise ValueError(f"Клиент с ID {client_id} не найден.")

    def delete(self, client_id: int):
        original_count = len(self.clients)
        self.clients = [c for c in self.clients if c.client_id != client_id]
        if len(self.clients) == original_count:
            raise ValueError(f"Клиент с ID {client_id} не найден.")

    def get_count(self) -> int:
        return len(self.clients)
