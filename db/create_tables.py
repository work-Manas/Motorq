if __name__ == "__main__":
    import sys
    import os
    sys.path.append(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))

    from flask import Flask
    from db.conn import get_db

    def create_tables():
        conn = get_db()
        cursor = conn.cursor()

        vehicles_table = """
        CREATE TABLE IF NOT EXISTS vehicles (
            vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
            vin VARCHAR(17) UNIQUE NOT NULL,
            manufacturer VARCHAR(100) NOT NULL,
            model VARCHAR(100) NOT NULL,
            fleet_id VARCHAR(100) NOT NULL,
            owner VARCHAR(255),
            status VARCHAR(50) DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_fleet_id (fleet_id),
            INDEX idx_status (status),
            INDEX idx_vin (vin)
        )
        """

        telemetry_table = """
        CREATE TABLE IF NOT EXISTS telemetry (
            telemetry_id INT AUTO_INCREMENT PRIMARY KEY,
            vehicle_id INT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            latitude DECIMAL(10, 8),
            longitude DECIMAL(11, 8),
            speed DECIMAL(5, 2),
            engine_status ENUM('On', 'Off', 'Idle'),
            fuel_battery_level DECIMAL(5, 2),
            odometer DECIMAL(10, 2),
            diagnostic_codes TEXT,
            FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id) ON DELETE CASCADE,
            INDEX idx_vehicle_id (vehicle_id),
            INDEX idx_timestamp (timestamp)
        )
        """

        try:
            cursor.execute(vehicles_table)
            cursor.execute(telemetry_table)
            conn.commit()
            print("Tables created successfully!")
        except Exception as e:
            print(f"Error creating tables: {e}")
            conn.rollback()
        finally:
            cursor.close()

    app = Flask(__name__)

    with app.app_context():
        create_tables()
