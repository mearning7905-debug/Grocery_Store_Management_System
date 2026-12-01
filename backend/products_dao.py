from sql_connection import get_sql_connection, init_db


def get_all_products(connection):
    cursor = connection.cursor()
    query = (
        "SELECT products.product_id, products.name, products.uom_id, "
        "products.price_per_unit, uom.uom_name "
        "FROM products INNER JOIN uom ON products.uom_id = uom.uom_id "
        "ORDER BY products.product_id DESC"
    )
    cursor.execute(query)
    response = []
    for (product_id, name, uom_id, price_per_unit, uom_name) in cursor:
        response.append({
            'product_id': product_id,
            'name': name,
            'uom_id': uom_id,
            'price_per_unit': float(price_per_unit),
            'uom_name': uom_name
        })
    cursor.close()
    return response


def _validate_product_payload(product):
    name = (product.get('product_name') or "").strip()
    if not name:
        raise ValueError("Product name is required.")

    try:
        uom_id = int(product.get('uom_id'))
    except (TypeError, ValueError):
        raise ValueError("Valid unit of measurement is required.")

    try:
        price_per_unit = float(product.get('price_per_unit'))
    except (TypeError, ValueError):
        raise ValueError("Valid price per unit is required.")

    if price_per_unit <= 0:
        raise ValueError("Price per unit must be greater than 0.")

    return name, uom_id, price_per_unit


def insert_new_product(connection, product):
    name, uom_id, price_per_unit = _validate_product_payload(product)
    cursor = connection.cursor()
    query = (
        "INSERT INTO products (name, uom_id, price_per_unit) "
        "VALUES (%s, %s, %s)"
    )
    cursor.execute(query, (name, uom_id, price_per_unit))
    connection.commit()
    product_id = cursor.lastrowid
    cursor.close()
    return product_id


def update_product(connection, product):
    try:
        product_id = int(product.get('product_id'))
    except (TypeError, ValueError):
        raise ValueError("Valid product_id is required.")

    name, uom_id, price_per_unit = _validate_product_payload(product)
    cursor = connection.cursor()
    query = (
        "UPDATE products SET name = %s, uom_id = %s, price_per_unit = %s "
        "WHERE product_id = %s"
    )
    cursor.execute(query, (name, uom_id, price_per_unit, product_id))
    connection.commit()
    updated = cursor.rowcount
    cursor.close()
    if updated == 0:
        raise ValueError(f"Product {product_id} not found.")
    return product_id


def delete_product(connection, product_id):
    try:
        pid = int(product_id)
    except (TypeError, ValueError):
        raise ValueError("Valid product_id is required.")

    cursor = connection.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM order_details WHERE product_id = %s",
        (pid,),
    )
    ref_count = cursor.fetchone()[0]
    if ref_count > 0:
        cursor.close()
        raise ValueError(
            "Cannot delete this product because it is referenced in existing orders."
        )

    cursor.execute("DELETE FROM products WHERE product_id = %s", (pid,))
    connection.commit()
    deleted_count = cursor.rowcount
    cursor.close()
    if deleted_count == 0:
        raise ValueError(f"Product {pid} not found.")
    return pid


if __name__ == '__main__':
    connection = get_sql_connection()
    init_db(connection)
    print(get_all_products(connection))
