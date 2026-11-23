import json
import os
from models.client import Client
from models.repository_base import ClientRepositoryInMemory


class Client_rep_json(ClientRepositoryBase):
    def __init__(self, file_path: str):
        super().__init__()  # Вызов конструктора родителя (создаст self.clients = [])
        self.file_path = file_path
        self._memory = ClientRepositoryInMemory()  # Композиция
        self.read_from_file()

    def read_from_file(self):
        if not os.path.exists(self.file_path):
            self.clients = []
            return
        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.clients = [Client(json.dumps(item)) for item in data]

    def write_to_file(self):
        with open(self.file_path, "w", encoding="utf-8") as f:
            data = [
                {
                    "client_id": c.client_id,
                    "last_name": c.last_name,
                    "first_name": c.first_name,
                    "passport_data": c.passport_data,
                    "phone_number": c.phone_number,
                }
                for c in self.clients
            ]
            json.dump(data, f, ensure_ascii=False, indent=4)

    # Делегирование (Прокси-методы)
    def get_all(self): return self._memory.get_all()
    def get_by_id(self, client_id): return self._memory.get_by_id(client_id)
    def get_k_n_short_list(self, k, n): return self._memory.get_k_n_short_list(k, n)
    def add(self, client): return self._memory.add(client)
    def update(self, client_id, new_client): return self._memory.update(client_id, new_client)
    def delete(self, client_id): return self._memory.delete(client_id)
    def get_count(self): return self._memory.get_count()    