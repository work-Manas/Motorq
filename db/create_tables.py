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

        # Vehicles table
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
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_fleet_id (fleet_id),
            INDEX idx_status (status),
            INDEX idx_vin (vin)
        )
        """

        # Telemetry table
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

        # Alerts table
        alerts_table = """
        CREATE TABLE IF NOT EXISTS alerts (
            alert_id INT AUTO_INCREMENT PRIMARY KEY,
            vehicle_id INT NOT NULL,
            alert_type ENUM('SpeedViolation', 'LowFuel', 'Diagnostic') NOT NULL,
            severity ENUM('Info', 'Warning', 'Critical') NOT NULL,
            message TEXT NOT NULL,
            telemetry_id INT NOT NULL,
            alert_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_resolved BOOLEAN DEFAULT FALSE,
            FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id) ON DELETE CASCADE,
            FOREIGN KEY (telemetry_id) REFERENCES telemetry(telemetry_id) ON DELETE CASCADE,
            INDEX idx_vehicle_id (vehicle_id),
            INDEX idx_alert_type (alert_type),
            INDEX idx_severity (severity),
            INDEX idx_is_resolved (is_resolved),
            INDEX idx_alert_time (alert_time)
        )
        """

        try:
            cursor.execute(vehicles_table)
            cursor.execute(telemetry_table)
            cursor.execute(alerts_table)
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
else:
    from db.conn import get_db
    from flask import current_app

    def create_tables():
        """Create all tables if they don't exist"""
        conn = get_db()
        cursor = conn.cursor()

        # Vehicles table
        vehicles_table = """
        CREATE TABLE IF NOT EXISTS vehicles (
            vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
            vin VARCHAR(17) UNIQUE NOT NULL,
            manufacturer VARCHAR(100) NOT NULL,
            model VARCHAR(100) NOT NULL,
            fleet_id INT,
            owner VARCHAR(255),
            status VARCHAR(50) DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """

        # Telemetry table
        telemetry_table = """
        CREATE TABLE IF NOT EXISTS telemetry (
            telemetry_id INT AUTO_INCREMENT PRIMARY KEY,
            vehicle_id INT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            latitude DECIMAL(10, 8),
            longitude DECIMAL(11, 8),
            speed DECIMAL(5, 2),
            engine_status VARCHAR(50),
            fuel_battery_level DECIMAL(5, 2),
            odometer DECIMAL(10, 2),
            diagnostic_codes TEXT,
            FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id) ON DELETE CASCADE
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

    def init_app(app):
        """Initialize database with Flask app"""
        with app.app_context():
            create_tables()
