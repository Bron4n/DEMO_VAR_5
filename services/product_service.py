from database.queries import execute, fetch_all, fetch_one


def get_categories():
    # Справочник категорий.
    return fetch_all("SELECT id, name FROM categories ORDER BY name")


def get_suppliers():
    # Справочник поставщиков.
    return fetch_all("SELECT id, name FROM suppliers ORDER BY name")


def get_manufacturers():
    # Производители из уже добавленных товаров.
    rows = fetch_all(
        """
        SELECT DISTINCT manufacturer
        FROM products
        WHERE manufacturer IS NOT NULL AND TRIM(manufacturer) != ''
        ORDER BY manufacturer
        """
    )
    return [row["manufacturer"] for row in rows]


def get_products(search_text="", supplier_id=None, sort_order=None):
    # Товары с поиском, фильтром и сортировкой.
    query = """
        SELECT
            products.id,
            products.name,
            categories.name AS category,
            products.category_id,
            products.description,
            products.manufacturer,
            suppliers.name AS supplier,
            products.supplier_id,
            products.price,
            products.discount,
            ROUND(products.price * (100 - products.discount) / 100, 2) AS final_price,
            products.quantity,
            products.unit,
            products.image_path
        FROM products
        JOIN categories ON categories.id = products.category_id
        JOIN suppliers ON suppliers.id = products.supplier_id
        WHERE 1 = 1
    """
    params = []

    if search_text:
        for word in search_text.split():
            query += """
                AND (
                    products.name LIKE ?
                    OR categories.name LIKE ?
                    OR products.description LIKE ?
                    OR products.manufacturer LIKE ?
                    OR suppliers.name LIKE ?
                    OR products.unit LIKE ?
                )
            """
            value = f"%{word}%"
            params.extend([value, value, value, value, value, value])

    if supplier_id:
        query += " AND products.supplier_id = ?"
        params.append(supplier_id)

    if sort_order == "quantity_asc":
        query += " ORDER BY products.quantity ASC, products.name"
    elif sort_order == "quantity_desc":
        query += " ORDER BY products.quantity DESC, products.name"
    else:
        query += " ORDER BY products.name"
    return fetch_all(query, params)


def get_product(product_id):
    # Один товар по ID.
    return fetch_one(
        """
        SELECT id, name, category_id, description, manufacturer, supplier_id,
               price, discount, quantity, unit, image_path
        FROM products
        WHERE id = ?
        """,
        (product_id,),
    )


def add_product(data):
    # Добавление товара.
    return execute(
        """
        INSERT INTO products (
            name, category_id, description, manufacturer, supplier_id,
            price, discount, quantity, unit, image_path
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        _product_params(data),
    )


def update_product(product_id, data):
    # Редактирование товара.
    execute(
        """
        UPDATE products
        SET name = ?, category_id = ?, description = ?, manufacturer = ?,
            supplier_id = ?, price = ?, discount = ?, quantity = ?,
            unit = ?, image_path = ?
        WHERE id = ?
        """,
        (*_product_params(data), product_id),
    )


def delete_product(product_id):
    # Удаление товара, если нет связи с заказом.
    execute("DELETE FROM products WHERE id = ?", (product_id,))


def _product_params(data):
    # Общий набор параметров для INSERT и UPDATE.
    return (
        data["name"],
        data["category_id"],
        data.get("description", ""),
        data.get("manufacturer", ""),
        data["supplier_id"],
        data["price"],
        data["discount"],
        data["quantity"],
        data.get("unit", "шт"),
        data.get("image_path", "resources/picture.png"),
    )
