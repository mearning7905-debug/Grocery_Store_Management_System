def get_uoms(connection):
    cursor = connection.cursor()
    query = "SELECT uom_id, uom_name FROM uom ORDER BY uom_id"
    cursor.execute(query)
    response = []
    for (uom_id, uom_name) in cursor:
        response.append({
            'uom_id': uom_id,
            'uom_name': uom_name
        })
    cursor.close()
    return response


def insert_uom(connection, uom_name):
    cleaned_name = (uom_name or "").strip()
    if not cleaned_name:
        raise ValueError("UOM name cannot be empty.")

    cursor = connection.cursor()
    cursor.execute(
        "SELECT uom_id FROM uom WHERE LOWER(uom_name) = LOWER(%s)",
        (cleaned_name,),
    )
    existing = cursor.fetchone()
    if existing is not None:
        cursor.close()
        raise ValueError(f"UOM '{cleaned_name}' already exists.")

    cursor.execute("INSERT INTO uom (uom_name) VALUES (%s)", (cleaned_name,))
    connection.commit()
    uom_id = cursor.lastrowid
    cursor.close()
    return uom_id


if __name__ == '__main__':
    from sql_connection import get_sql_connection, init_db

    connection = get_sql_connection()
    init_db(connection)
    print(get_uoms(connection))
