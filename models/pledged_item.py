class PledgedItemShort:
    def __init__(self, item_id: int, item_name: str, app_value: float):
        self.item_id = item_id
        self.item_name = item_name
        self.app_value = app_value

    def __str__(self) -> str:
        return f"[{self.item_id}] {self.item_name} (оценка: {self.app_value:.2f} ₽)"


class PledgedItem:
    def __init__(self, item_id: int, item_name: str, description: str, app_value: float):
        self.item_id = self._validate_id(item_id, "item_id")
        self.item_name = self._validate_string(item_name, "Название товара")
        self.description = self._validate_string(description, "Описание")
        self.app_value = self._validate_value(app_value, "Оценочная стоимость")

    @staticmethod
    def _validate_id(value, field_name: str) -> int:
        if not isinstance(value, int) or value <= 0:
            raise ValueError(f"Поле '{field_name}' должно быть положительным целым числом.")
        return value

    @staticmethod
    def _validate_string(value: str, field_name: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Поле '{field_name}' не может быть пустым.")
        return value.strip()

    @staticmethod
    def _validate_value(value, field_name: str) -> float:
        try:
            num = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Поле '{field_name}' должно быть числом.")
        if num <= 0:
            raise ValueError(f"Поле '{field_name}' должно быть больше нуля.")
        return round(num, 2)

    def __str__(self) -> str:
        return f"Товар #{self.item_id}: {self.item_name} — {self.app_value:.2f} ₽ ({self.description})"


class PledgedItemMapper:
    @staticmethod
    def short_version(item: PledgedItem) -> PledgedItemShort:
        return PledgedItemShort(item.item_id, item.item_name, item.app_value)
