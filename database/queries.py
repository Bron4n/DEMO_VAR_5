from database.db import get_connection


def fetch_all(query, params=()):
    # SELECT с возвратом всех строк.
    with get_connection() as connection:
        cursor = connection.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def fetch_one(query, params=()):
    # SELECT с возвратом одной строки.
    with get_connection() as connection:
        cursor = connection.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None


def execute(query, params=()):
    # INSERT, UPDATE или DELETE с сохранением изменений.
    with get_connection() as connection:
        cursor = connection.execute(query, params)
        connection.commit()
        return cursor.lastrowid
