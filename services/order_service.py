from database.queries import execute, fetch_all, fetch_one


def get_orders():
    # Список заказов с клиентом и количеством позиций.
    return fetch_all(
        """
        SELECT orders.id, users.full_name, orders.order_date,
               SUM(order_items.quantity) AS items_count
        FROM orders
        JOIN users ON users.id = orders.user_id
        LEFT JOIN order_items ON order_items.order_id = orders.id
        GROUP BY orders.id, users.full_name, orders.order_date
        ORDER BY orders.order_date DESC
        """
    )


def get_order(order_id):
    # Один заказ по ID.
    return fetch_one(
        "SELECT id, user_id, order_date FROM orders WHERE id = ?",
        (order_id,),
    )


def get_users():
    # Пользователи для выбора клиента в заказе.
    return fetch_all("SELECT id, full_name FROM users ORDER BY full_name")


def add_order(user_id, order_date):
    # Добавление заказа без состава.
    return execute(
        "INSERT INTO orders (user_id, order_date) VALUES (?, ?)",
        (user_id, order_date),
    )


def update_order(order_id, user_id, order_date):
    # Редактирование клиента и даты заказа.
    execute(
        "UPDATE orders SET user_id = ?, order_date = ? WHERE id = ?",
        (user_id, order_date, order_id),
    )


def delete_order(order_id):
    # Удаление заказа вместе с составом.
    execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
    execute("DELETE FROM orders WHERE id = ?", (order_id,))
