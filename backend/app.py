from flask import Flask, app
from config import Config
from extensions import db 
from flask_jwt_extended import JWTManager
from routes.auth import auth_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config['JWT_SECRET_KEY'] = 'super-secret-key'

    jwt = JWTManager(app)

    db.init_app(app)

    with app.app_context():
        import models

        from routes.main_routes import main
        from routes import sports_bp, ground_bp, booking_bp

        app.register_blueprint(main)
        app.register_blueprint(sports_bp)
        app.register_blueprint(ground_bp)
        app.register_blueprint(booking_bp)
        app.register_blueprint(auth_bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)