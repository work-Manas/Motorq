from flask import Blueprint, request, jsonify
from models.vehicle import create_vehicle, get_vehicle_by_id, list_vehicles, delete_vehicle

vehicles_bp = Blueprint('vehicles', __name__)


@vehicles_bp.route('', methods=['POST'])
def add_vehicle():
    data = request.json
    required_fields = ['vin', 'manufacturer', 'model',
                       'fleet_id', 'owner_operator', 'registration_status']

    missing = [field for field in required_fields if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {missing}"}), 400

    try:
        vehicle_id = create_vehicle(
            vin=data['vin'],
            manufacturer=data['manufacturer'],
            model=data['model'],
            fleet_id=data['fleet_id'],
            owner=data['owner_operator'],
            status=data['registration_status']
        )
        return jsonify({"message": "Vehicle created", "vehicle_id": vehicle_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@vehicles_bp.route('', methods=['GET'])
def get_vehicles():
    try:
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
    except ValueError:
        return jsonify({"error": "Limit and offset must be integers"}), 400

    try:
        vehicles = list_vehicles(offset=offset, limit=limit)
        return jsonify(vehicles), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@vehicles_bp.route('/<int:vehicle_id>', methods=['GET'])
def get_vehicle(vehicle_id):
    vehicle = get_vehicle_by_id(vehicle_id)
    if vehicle:
        return jsonify(vehicle), 200
    else:
        return jsonify({"error": "Vehicle not found"}), 404


@vehicles_bp.route('/<int:vehicle_id>', methods=['DELETE'])
def remove_vehicle(vehicle_id):
    try:
        success = delete_vehicle(vehicle_id)
        if success:
            return jsonify({"message": "Vehicle deleted"}), 200
        else:
            return jsonify({"error": "Vehicle not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500
