from db.conn import get_db


def insert_telemetry(vehicle_id, timestamp, latitude, longitude, speed, engine_status,
                     fuel_battery_level, odometer, diagnostic_codes):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    query = """
        INSERT INTO telemetry 
        (vehicle_id, timestamp, latitude, longitude, speed, engine_status, fuel_battery_level, odometer, diagnostic_codes)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(query, (vehicle_id, timestamp, latitude, longitude, speed, engine_status,
                           fuel_battery_level, odometer, diagnostic_codes))
    conn.commit()
    telemetry_id = cursor.lastrowid
    cursor.close()
    return telemetry_id


def get_latest_telemetry(vehicle_id):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT * FROM telemetry
        WHERE vehicle_id = %s
        ORDER BY timestamp DESC
        LIMIT 1
    """
    cursor.execute(query, (vehicle_id,))
    record = cursor.fetchone()
    cursor.close()
    return record


def get_telemetry_by_id(telemetry_id):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    query = "SELECT * FROM telemetry WHERE telemetry_id = %s"
    cursor.execute(query, (telemetry_id,))
    record = cursor.fetchone()
    cursor.close()
    return record


def get_telemetry_ids_by_vin(vin, limit=100):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT t.telemetry_id, t.timestamp 
        FROM telemetry t
        JOIN vehicles v ON t.vehicle_id = v.vehicle_id
        WHERE v.vin = %s
        ORDER BY t.timestamp DESC
        LIMIT %s
    """
    cursor.execute(query, (vin, limit))
    records = cursor.fetchall()
    cursor.close()
    return records


def get_fleet_analytics_data(fleet_id, start_time, end_time):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT t.vehicle_id, t.fuel_battery_level, t.odometer, t.timestamp
        FROM telemetry t
        JOIN vehicles v ON t.vehicle_id = v.vehicle_id
        WHERE v.fleet_id = %s 
        AND t.timestamp >= %s 
        AND t.timestamp <= %s
        ORDER BY t.vehicle_id, t.timestamp
    """
    cursor.execute(query, (fleet_id, start_time, end_time))
    records = cursor.fetchall()
    cursor.close()
    return records
