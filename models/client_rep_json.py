import json
import os
from models.client import Client
from models.repository_base import ClientRepositoryInMemory


class Client_rep_json:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self._memory = ClientRepositoryInMemory()
        self.read_from_file()

    def read_from_file(self):
        if not os.path.exists(self.file_path):
            return
        with open(self.file_path, "r", encoding="utf-8") as file:
            content = file.read().strip()
            if not content:
                return
            data = json.loads(content)
            if not isinstance(data, list):
                raise ValueError("JSON-файл должен содержать список объектов клиентов.")
            self._memory.clients = [Client(item) for item in data]

    def write_to_file(self):
        with open(self.file_path, "w", encoding="utf-8") as file:
            data = [
                {
                    "client_id": c.client_id,
                    "last_name": c.last_name,
                    "first_name": c.first_name,
                    "passport_data": c.passport_data,
                    "phone_number": c.phone_number,
                }
                for c in self._memory.clients
            ]
            json.dump(data, file, ensure_ascii=False, indent=4)

    def get_all(self):
        return self._memory.get_all()

    def get_by_id(self, client_id):
        return self._memory.get_by_id(client_id)

    def get_k_n_short_list(self, k, n):
        return self._memory.get_k_n_short_list(k, n)

    def add(self, client):
        self._memory.add(client)
        self.write_to_file()

    def update(self, client_id, new_client):
        self._memory.update(client_id, new_client)
        self.write_to_file()

    def delete(self, client_id):
        self._memory.delete(client_id)
        self.write_to_file()

    def get_count(self):
        return self._memory.get_count()
