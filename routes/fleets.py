from flask import Blueprint, request, jsonify
from models.telemetry import get_fleet_analytics_data
from models.vehicle import get_vehicles_by_fleet
from datetime import datetime, timedelta

fleets_bp = Blueprint('fleets', __name__)


def avg_fuel(fleet_id):
    try:
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=24)

        telemetry_data = get_fleet_analytics_data(
            fleet_id, start_time, end_time)

        if not telemetry_data:
            return 0.0

        total_fuel = sum(record['fuel_battery_level']
                         for record in telemetry_data if record['fuel_battery_level'] is not None)
        valid_records = len(
            [record for record in telemetry_data if record['fuel_battery_level'] is not None])

        if valid_records == 0:
            return 0.0

        avg_fuel_level = total_fuel / valid_records
        return round(avg_fuel_level, 2)

    except Exception as e:
        print(f"Error calculating average fuel: {e}")
        return 0.0


def total_dist(fleet_id):
    try:
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=24)

        telemetry_data = get_fleet_analytics_data(
            fleet_id, start_time, end_time)

        if not telemetry_data:
            return 0.0

        vehicles_data = {}
        for record in telemetry_data:
            vehicle_id = record['vehicle_id']
            if vehicle_id not in vehicles_data:
                vehicles_data[vehicle_id] = []
            vehicles_data[vehicle_id].append(record)

        total_distance = 0.0

        for vehicle_id, records in vehicles_data.items():
            odometer_readings = [float(r['odometer'])
                                 for r in records if r['odometer'] is not None]
            if len(odometer_readings) >= 2:
                vehicle_distance = max(odometer_readings) - \
                    min(odometer_readings)
                total_distance += vehicle_distance

        return round(total_distance, 2)

    except Exception as e:
        print(f"Error calculating total distance: {e}")
        return 0.0


def vehicle_status_count(fleet_id):
    try:
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=24)

        all_vehicles = get_vehicles_by_fleet(fleet_id)
        telemetry_data = get_fleet_analytics_data(
            fleet_id, start_time, end_time)

        if not all_vehicles:
            return {"active": 0, "inactive": 0}

        active_vehicle_ids = set(record['vehicle_id']
                                 for record in telemetry_data)
        total_vehicles = len(all_vehicles)
        active_count = len(active_vehicle_ids)
        inactive_count = total_vehicles - active_count

        return {"active": active_count, "inactive": inactive_count}

    except Exception as e:
        print(f"Error calculating vehicle status: {e}")
        return {"active": 0, "inactive": 0}


@fleets_bp.route('/analytics/<fleet_id>', methods=['GET'])
def get_fleet_analytics(fleet_id):
    try:
        average_fuel = avg_fuel(fleet_id)
        total_distance = total_dist(fleet_id)
        vehicle_status = vehicle_status_count(fleet_id)

        analytics = {
            "fleet_id": fleet_id,
            "analytics": {
                "average_fuel_battery_level": average_fuel,
                "total_distance_24h": total_distance,
                "active_vehicles": vehicle_status["active"],
                "inactive_vehicles": vehicle_status["inactive"]
            },
            "period": "last_24_hours",
            "timestamp": datetime.now().isoformat()
        }

        return jsonify(analytics), 200

    except Exception as e:
        return jsonify({"error": f"Failed to get fleet analytics: {str(e)}"}), 500
