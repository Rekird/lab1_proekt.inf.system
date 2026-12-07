import os

db_config = {
    "dbname": "lombard_db",
    "user": "postgres",
    "password": os.environ.get("DB_PASSWORD"),
    "host": "localhost",
    "port": "5432",
}
