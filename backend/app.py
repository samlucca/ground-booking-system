from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    with app.app_context():
        import models

        # ✅ MOVE THESE INSIDE
        from routes.main_routes import main
        from routes import sports_bp, ground_bp

        app.register_blueprint(main)
        app.register_blueprint(sports_bp)
        app.register_blueprint(ground_bp)

    return app


# Optional: run server
if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)