from datetime import date, datetime


class ContractShort:
    def __init__(
        self,
        contract_id: int,
        client_id: int,
        item_id: int,
        loan_amount: float,
        commission: float,
        due_date: str,
        is_confiscated: bool,
    ):
        self.contract_id = contract_id
        self.client_id = client_id
        self.item_id = item_id
        self.loan_amount = loan_amount
        self.commission = commission
        self.due_date = due_date
        self.is_confiscated = is_confiscated

    def __str__(self) -> str:
        status = "Конфискован" if self.is_confiscated else f"До {self.due_date}"
        return (
            f"Договор #{self.contract_id} (Клиент #{self.client_id}, Товар #{self.item_id}) "
            f"— {self.loan_amount:.2f} ₽ + комиссия {self.commission:.2f} ₽ [{status}]"
        )


class Contract:
    def __init__(
        self,
        contract_id: int,
        client_id: int,
        item_id: int,
        loan_amount: float,
        commission: float,
        due_date: str,
        is_confiscated: bool = False,
    ):
        self.contract_id = self._validate_id(contract_id, "contract_id")
        self.client_id = self._validate_id(client_id, "client_id")
        self.item_id = self._validate_id(item_id, "item_id")
        self.loan_amount = self._validate_positive(loan_amount, "Сумма выдачи")
        self.commission = self._validate_non_negative(commission, "Комиссионные")
        self.due_date = self._validate_date(due_date)
        self.is_confiscated = bool(is_confiscated)

    @staticmethod
    def _validate_id(value, field_name: str) -> int:
        if not isinstance(value, int) or value <= 0:
            raise ValueError(f"Поле '{field_name}' должно быть положительным целым числом.")
        return value

    @staticmethod
    def _validate_positive(value, field_name: str) -> float:
        try:
            num = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Поле '{field_name}' должно быть числом.")
        if num <= 0:
            raise ValueError(f"Поле '{field_name}' должно быть больше нуля.")
        return round(num, 2)

    @staticmethod
    def _validate_non_negative(value, field_name: str) -> float:
        try:
            num = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Поле '{field_name}' должно быть числом.")
        if num < 0:
            raise ValueError(f"Поле '{field_name}' не может быть отрицательным.")
        return round(num, 2)

    @staticmethod
    def _validate_date(value: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Срок возврата (due_date) обязателен (формат ГГГГ-ММ-ДД).")
        cleaned = value.strip()
        try:
            datetime.strptime(cleaned, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Срок возврата должен быть в формате ГГГГ-ММ-ДД.")
        return cleaned

    def is_overdue(self, today: date = None) -> bool:
        check_date = today or date.today()
        due = datetime.strptime(self.due_date, "%Y-%m-%d").date()
        return check_date > due and not self.is_confiscated

    def confiscate(self):
        self.is_confiscated = True

    def total_repayment(self) -> float:
        return round(self.loan_amount + self.commission, 2)


class ContractMapper:
    @staticmethod
    def short_version(contract: Contract) -> ContractShort:
        return ContractShort(
            contract.contract_id,
            contract.client_id,
            contract.item_id,
            contract.loan_amount,
            contract.commission,
            contract.due_date,
            contract.is_confiscated,
        )
