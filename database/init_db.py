from pathlib import Path

from database.db import BASE_DIR, get_connection


CREATE_SQL = BASE_DIR / "sql_tema" / "create_sql.txt"
INSERT_SQL = BASE_DIR / "sql_tema" / "insert_sql.txt"


def init_database():
    # Создает таблицы и заполняет только пустую базу.
    with get_connection() as connection:
        connection.executescript(CREATE_SQL.read_text(encoding="utf-8"))

        users_count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        products_count = connection.execute("SELECT COUNT(*) FROM products").fetchone()[0]

        if users_count == 0 and products_count == 0:
            connection.executescript(INSERT_SQL.read_text(encoding="utf-8"))

        connection.commit()
