import json
import os
from models.contract import Contract, ContractMapper
from models.repository_base import ClientRepositoryInMemory


class Contract_rep_json(ClientRepositoryInMemory):
    def __init__(self, file_path: str):
        super().__init__()
        self.file_path = file_path
        self.read_from_file()

    def read_from_file(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.clients = [
                    Contract(
                        c["contract_id"],
                        c["client_id"],
                        c["item_id"],
                        c["loan_amount"],
                        c["commission"],
                        c["due_date"],
                        c.get("is_confiscated", False),
                    )
                    for c in data
                ]
        else:
            self.clients = []

    def write_to_file(self):
        data = [
            {
                "contract_id": c.contract_id,
                "client_id": c.client_id,
                "item_id": c.item_id,
                "loan_amount": c.loan_amount,
                "commission": c.commission,
                "due_date": c.due_date,
                "is_confiscated": c.is_confiscated,
            }
            for c in self.clients
        ]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def get_by_id(self, contract_id: int) -> Contract:
        for c in self.clients:
            if c.contract_id == contract_id:
                return c
        raise ValueError(f"Договор с ID {contract_id} не найден.")

    def get_k_n_short_list(self, k: int, n: int) -> list:
        self._validate_page(k, n)
        start = (n - 1) * k
        return [ContractMapper.short_version(c) for c in self.clients[start : start + k]]

    def add(self, contract: Contract):
        new_id = max((c.contract_id for c in self.clients), default=0) + 1
        contract.contract_id = new_id
        self.clients.append(contract)
        self.write_to_file()

    def update(self, contract_id: int, new_contract: Contract):
        for idx, c in enumerate(self.clients):
            if c.contract_id == contract_id:
                new_contract.contract_id = contract_id
                self.clients[idx] = new_contract
                self.write_to_file()
                return
        raise ValueError(f"Договор с ID {contract_id} не найден.")

    def delete(self, contract_id: int):
        for idx, c in enumerate(self.clients):
            if c.contract_id == contract_id:
                del self.clients[idx]
                self.write_to_file()
                return
        raise ValueError(f"Договор с ID {contract_id} не найден.")
