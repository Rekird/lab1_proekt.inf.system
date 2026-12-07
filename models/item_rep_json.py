import json
import os
from models.pledged_item import PledgedItem, PledgedItemMapper
from models.repository_base import ClientRepositoryInMemory


class PledgedItem_rep_json(ClientRepositoryInMemory):
    def __init__(self, file_path: str):
        super().__init__()
        self.file_path = file_path
        self.read_from_file()

    def read_from_file(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.clients = [
                    PledgedItem(
                        item["item_id"],
                        item["item_name"],
                        item["description"],
                        item["app_value"],
                    )
                    for item in data
                ]
        else:
            self.clients = []

    def write_to_file(self):
        data = [
            {
                "item_id": item.item_id,
                "item_name": item.item_name,
                "description": item.description,
                "app_value": item.app_value,
            }
            for item in self.clients
        ]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def get_by_id(self, item_id: int) -> PledgedItem:
        for item in self.clients:
            if item.item_id == item_id:
                return item
        raise ValueError(f"Товар с ID {item_id} не найден.")

    def get_k_n_short_list(self, k: int, n: int) -> list:
        self._validate_page(k, n)
        start = (n - 1) * k
        return [PledgedItemMapper.short_version(i) for i in self.clients[start : start + k]]

    def add(self, item: PledgedItem):
        new_id = max((i.item_id for i in self.clients), default=0) + 1
        item.item_id = new_id
        self.clients.append(item)
        self.write_to_file()

    def update(self, item_id: int, new_item: PledgedItem):
        for idx, item in enumerate(self.clients):
            if item.item_id == item_id:
                new_item.item_id = item_id
                self.clients[idx] = new_item
                self.write_to_file()
                return
        raise ValueError(f"Товар с ID {item_id} не найден.")

    def delete(self, item_id: int):
        for idx, item in enumerate(self.clients):
            if item.item_id == item_id:
                del self.clients[idx]
                self.write_to_file()
                return
        raise ValueError(f"Товар с ID {item_id} не найден.")
