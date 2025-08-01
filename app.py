
from flask import Flask
from routes.vehicles import vehicles_bp
from routes.telemetry import telemetry_bp
from routes.fleets import fleets_bp
from db.conn import close_db


def create_app():
    app = Flask(__name__)

    app.teardown_appcontext(close_db)

    app.register_blueprint(vehicles_bp, url_prefix='/vehicles')
    app.register_blueprint(telemetry_bp, url_prefix='/telemetry')
    app.register_blueprint(fleets_bp, url_prefix='/fleets')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
