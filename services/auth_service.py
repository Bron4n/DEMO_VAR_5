from database.queries import fetch_one


def authenticate(login, password):
    # Проверка логина и пароля по базе.
    login = login.strip()
    password = password.strip()

    if not login or not password:
        return None

    return fetch_one(
        """
        SELECT users.id, users.full_name, users.login, roles.name AS role
        FROM users
        JOIN roles ON roles.id = users.role_id
        WHERE users.login = ? AND users.password = ?
        """,
        (login, password),
    )
