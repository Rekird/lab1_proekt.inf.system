import os

db_config = {
    "dbname": "lombard_db",       # имя базы данных, созданной на шаге 1
    "user": "postgres",            # пользователь по умолчанию
    "password": os.environ.get("1234"),  # пароль из переменной окружения
    "host": "localhost",           # или "127.0.0.1"
    "port": "5432",                # стандартный порт PostgreSQL
}