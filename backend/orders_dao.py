from datetime import datetime
from sql_connection import get_sql_connection, init_db


def insert_order(connection, order):
    customer_name = (order.get('customer_name') or "").strip()
    if not customer_name:
        raise ValueError("Customer name is required.")

    raw_details = order.get('order_details') or []
    if not raw_details:
        raise ValueError("Order must contain at least one item.")

    aggregated_items = {}
    computed_grand_total = 0.0

    for item in raw_details:
        try:
            product_id = int(item.get('product_id'))
        except (TypeError, ValueError):
            raise ValueError("Every order item must have a valid product selected.")

        try:
            quantity = float(item.get('quantity'))
        except (TypeError, ValueError):
            raise ValueError("Every order item must have a valid quantity.")

        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0.")

        try:
            total_price = float(item.get('total_price'))
        except (TypeError, ValueError):
            raise ValueError("Every order item must have a valid total price.")

        if total_price < 0:
            raise ValueError("Item total price cannot be negative.")

        computed_grand_total += total_price
        if product_id in aggregated_items:
            aggregated_items[product_id]['quantity'] += quantity
            aggregated_items[product_id]['total_price'] += total_price
        else:
            aggregated_items[product_id] = {
                'quantity': quantity,
                'total_price': total_price,
            }

    try:
        grand_total = float(order.get('grand_total', computed_grand_total))
    except (TypeError, ValueError):
        grand_total = computed_grand_total

    if grand_total < 0:
        raise ValueError("Grand total cannot be negative.")

    cursor = connection.cursor()
    order_query = (
        "INSERT INTO orders (customer_name, total, datetime) "
        "VALUES (%s, %s, %s)"
    )
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(order_query, (customer_name, grand_total, now_str))
    order_id = cursor.lastrowid

    order_details_query = (
        "INSERT INTO order_details (order_id, product_id, quantity, total_price) "
        "VALUES (%s, %s, %s, %s)"
    )
    order_details_data = [
        (order_id, pid, values['quantity'], values['total_price'])
        for pid, values in aggregated_items.items()
    ]
    cursor.executemany(order_details_query, order_details_data)

    connection.commit()
    cursor.close()
    return order_id


def get_order_details(connection, order_id):
    cursor = connection.cursor()
    query = (
        "SELECT order_details.order_id, order_details.product_id, "
        "order_details.quantity, order_details.total_price, "
        "products.name, products.price_per_unit, uom.uom_name "
        "FROM order_details "
        "LEFT JOIN products ON order_details.product_id = products.product_id "
        "LEFT JOIN uom ON products.uom_id = uom.uom_id "
        "WHERE order_details.order_id = %s"
    )
    cursor.execute(query, (order_id,))

    records = []
    for (oid, product_id, quantity, total_price, product_name, price_per_unit, uom_name) in cursor:
        records.append({
            'order_id': oid,
            'product_id': product_id,
            'quantity': float(quantity),
            'total_price': float(total_price),
            'product_name': product_name or f"Product #{product_id}",
            'price_per_unit': float(price_per_unit) if price_per_unit is not None else 0.0,
            'uom_name': uom_name or ''
        })

    cursor.close()
    return records


def _format_datetime(dt_value):
    if isinstance(dt_value, datetime):
        return dt_value.strftime("%Y-%m-%d %H:%M:%S")
    return str(dt_value)


def get_all_orders(connection):
    cursor = connection.cursor()
    query = "SELECT order_id, customer_name, total, datetime FROM orders ORDER BY order_id DESC"
    cursor.execute(query)
    response = []
    for (order_id, customer_name, total, dt) in cursor:
        response.append({
            'order_id': order_id,
            'customer_name': customer_name,
            'total': float(total),
            'datetime': _format_datetime(dt),
        })
    cursor.close()

    for record in response:
        record['order_details'] = get_order_details(connection, record['order_id'])

    return response


def get_order_by_id(connection, order_id):
    cursor = connection.cursor()
    query = "SELECT order_id, customer_name, total, datetime FROM orders WHERE order_id = %s"
    cursor.execute(query, (order_id,))
    row = cursor.fetchone()
    cursor.close()
    if row is None:
        return None
    oid, customer_name, total, dt = row
    return {
        'order_id': oid,
        'customer_name': customer_name,
        'total': float(total),
        'datetime': _format_datetime(dt),
        'order_details': get_order_details(connection, oid),
    }


if __name__ == '__main__':
    connection = get_sql_connection()
    init_db(connection)
    print(get_all_orders(connection))
