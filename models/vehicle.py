from db.conn import getDb
from flask import Flask


def createVehicle(vin, manufacturer, model, fleetId, owner, status):
    conn = getDb()
    cursor = conn.cursor(dictionary=True)
    query = """
        INSERT INTO vehicles 
        (vin, manufacturer, model, fleetId, owner, status, created_at, updated_at)
        VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())
    """
    cursor.execute(query, (vin, manufacturer, model, fleetId,
                   owner, status))
    conn.commit()
    vehicleId = cursor.lastrowid
    cursor.close()
    return vehicleId


def getVehicleById(vehicleId):
    conn = getDb()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM vehicles WHERE vehicle_id = %s", (vehicleId,))
    vehicle = cursor.fetchone()
    cursor.close()
    return vehicle


def listVehicles(offset=0, limit=100):
    conn = getDb()
    cursor = conn.cursor()
    query = "SELECT * FROM vehicles ORDER BY vehicle_id LIMIT %s OFFSET %s"
    cursor.execute(query, (limit, offset))
    vehicles = cursor.fetchall()
    cursor.close()
    return vehicles


def deleteVehicle(vehicleId):
    conn = getDb()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM vehicles WHERE vehicle_id = %s", (vehicleId,))
    conn.commit()
    deletedRows = cursor.rowcount
    cursor.close()
    return deletedRows > 0
