from db.conn import get_db


def create_vehicle(vin, manufacturer, model, fleet_id, owner, status):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    query = """
        INSERT INTO vehicles 
        (vin, manufacturer, model, fleet_id, owner, status, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, NOW())
    """
    cursor.execute(query, (vin, manufacturer, model, fleet_id,
                   owner, status))
    conn.commit()
    vehicle_id = cursor.lastrowid
    cursor.close()
    return vehicle_id


def get_vehicle_by_id(vehicle_id):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM vehicles WHERE vehicle_id = %s", (vehicle_id,))
    vehicle = cursor.fetchone()
    cursor.close()
    return vehicle


def list_vehicles(offset=0, limit=100):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    query = "SELECT * FROM vehicles ORDER BY vehicle_id LIMIT %s OFFSET %s"
    cursor.execute(query, (limit, offset))
    vehicles = cursor.fetchall()
    cursor.close()
    return vehicles


def delete_vehicle(vehicle_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM vehicles WHERE vehicle_id = %s", (vehicle_id,))
    conn.commit()
    deleted_rows = cursor.rowcount
    cursor.close()
    return deleted_rows > 0


def get_vehicle_by_vin(vin):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM vehicles WHERE vin = %s", (vin,))
    vehicle = cursor.fetchone()
    cursor.close()
    return vehicle


def get_vehicles_by_fleet(fleet_id):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM vehicles WHERE fleet_id = %s", (fleet_id,))
    vehicles = cursor.fetchall()
    cursor.close()
    return vehicles
