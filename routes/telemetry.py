from flask import Blueprint, request, jsonify
from models.telemetry import (
    insert_telemetry,
    get_latest_telemetry,
    get_telemetry_by_id,
    get_telemetry_ids_by_vin
)
from models.vehicle import get_vehicle_by_vin
from datetime import datetime

telemetry_bp = Blueprint('telemetry', __name__)


@telemetry_bp.route('/receive', methods=['POST'])
def receive_telemetry():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400

        if 'vin' in data:
            result = process_single_telemetry(data)
            if 'error' in result:
                return jsonify(result), 400
            return jsonify(result), 201

        if 'vehicles' in data and isinstance(data['vehicles'], list):
            results = []
            for vehicle_data in data['vehicles']:
                result = process_single_telemetry(vehicle_data)
                results.append(result)
            return jsonify({'results': results}), 201

        return jsonify({'error': 'Invalid data format. Expected "vin" or "vehicles" array'}), 400

    except Exception as e:
        return jsonify({'error': str(e)}), 500


def process_single_telemetry(data):
    try:
        required_fields = ['vin', 'latitude', 'longitude', 'speed', 'engine_status',
                           'fuel_battery_level', 'odometer']
        for field in required_fields:
            if field not in data:
                return {'error': f'Missing required field: {field}'}

        # Get vehicle by VIN
        vehicle = get_vehicle_by_vin(data['vin'])
        if not vehicle:
            return {'error': f'Vehicle with VIN {data["vin"]} not found'}

        # Parse timestamp or use current time
        timestamp = data.get('timestamp')
        if timestamp:
            # Try to parse ISO format timestamp
            try:
                timestamp = datetime.fromisoformat(
                    timestamp.replace('Z', '+00:00'))
            except ValueError:
                timestamp = datetime.now()
        else:
            timestamp = datetime.now()

        # Insert telemetry data
        telemetry_id = insert_telemetry(
            vehicle_id=vehicle['vehicle_id'],
            timestamp=timestamp,
            latitude=data['latitude'],
            longitude=data['longitude'],
            speed=data['speed'],
            engine_status=data['engine_status'],
            fuel_battery_level=data['fuel_battery_level'],
            odometer=data['odometer'],
            diagnostic_codes=data.get('diagnostic_codes', None)
        )

        return {
            'success': True,
            'vin': data['vin'],
            'vehicle_id': vehicle['vehicle_id'],
            'telemetry_id': telemetry_id
        }

    except Exception as e:
        return {'error': f'Error processing telemetry for VIN {data.get("vin", "unknown")}: {str(e)}'}


@telemetry_bp.route('/latest', methods=['POST'])
def get_latest_telemetry_by_vin():
    try:
        data = request.get_json()

        if not data or 'vin' not in data:
            return jsonify({'error': 'VIN is required in JSON body'}), 400

        # Get vehicle by VIN
        vehicle = get_vehicle_by_vin(data['vin'])
        if not vehicle:
            return jsonify({'error': f'Vehicle with VIN {data["vin"]} not found'}), 404

        # Get latest telemetry
        telemetry = get_latest_telemetry(vehicle['vehicle_id'])
        if not telemetry:
            return jsonify({'error': 'No telemetry data found for this vehicle'}), 404

        return jsonify({
            'vin': data['vin'],
            'vehicle_id': vehicle['vehicle_id'],
            'latest_telemetry': telemetry
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@telemetry_bp.route('/ids', methods=['POST'])
def get_telemetry_ids():
    try:
        data = request.get_json()

        if not data or 'vin' not in data:
            return jsonify({'error': 'VIN is required in JSON body'}), 400

        # Get vehicle by VIN
        vehicle = get_vehicle_by_vin(data['vin'])
        if not vehicle:
            return jsonify({'error': f'Vehicle with VIN {data["vin"]} not found'}), 404

        # Get optional parameters
        limit = data.get('limit', 100)

        # Get telemetry IDs
        telemetry_ids = get_telemetry_ids_by_vin(data['vin'], limit)

        return jsonify({
            'vin': data['vin'],
            'vehicle_id': vehicle['vehicle_id'],
            'total_ids': len(telemetry_ids),
            'telemetry_ids': telemetry_ids
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@telemetry_bp.route('/data/<int:telemetry_id>', methods=['GET'])
def get_telemetry_data(telemetry_id):
    try:
        telemetry_data = get_telemetry_by_id(telemetry_id)

        if not telemetry_data:
            return jsonify({'error': f'Telemetry data with ID {telemetry_id} not found'}), 404

        return jsonify({
            'telemetry_id': telemetry_id,
            'telemetry_data': telemetry_data
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
