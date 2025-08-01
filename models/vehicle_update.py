from db.conn import get_db

def update_vehicle(vehicle_id, data):
    conn = get_db()
    cursor = conn.cursor()
    
    allowed_fields = ['vin', 'manufacturer', 'model', 'fleet_id', 'owner', 'status']
    updates = []
    values = []
    
    for field in allowed_fields:
        if field in data:
            updates.append(f"{field} = %s")
            values.append(data[field])
    
    if not updates:
        return False
    
    values.append(vehicle_id)
    query = f"UPDATE vehicles SET {', '.join(updates)} WHERE vehicle_id = %s"
    
    cursor.execute(query, values)
    success = cursor.rowcount > 0
    conn.commit()
    cursor.close()
    return success
