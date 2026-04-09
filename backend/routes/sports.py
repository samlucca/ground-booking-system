from flask import Blueprint, request, jsonify
from extensions import db
from models import Sport, User
from flask_jwt_extended import jwt_required, get_jwt_identity

sports_bp = Blueprint('sports', __name__)


# ➤ Helper: Check Admin Role
def is_admin(user_id):
    user = User.query.get(user_id)
    return user and user.role == "admin"


# ➤ Add Sport (ADMIN ONLY)
@sports_bp.route('/sports', methods=['POST'])
@jwt_required()
def add_sport():
    user_id = get_jwt_identity()

    # 🔐 Role check
    if not is_admin(user_id):
        return jsonify({"error": "Admin access required"}), 403

    data = request.get_json()
    name = data.get('name')

    if not name:
        return jsonify({"error": "Sport name is required"}), 400

    # ✅ Prevent duplicate sports
    existing = Sport.query.filter_by(name=name).first()
    if existing:
        return jsonify({"error": "Sport already exists"}), 400

    sport = Sport(name=name)
    db.session.add(sport)
    db.session.commit()

    return jsonify({
        "message": "Sport added successfully",
        "sport": {
            "id": sport.id,
            "name": sport.name
        }
    }), 201


# ➤ Get All Sports (PUBLIC)
@sports_bp.route('/sports', methods=['GET'])
def get_sports():
    sports = Sport.query.all()

    result = [
        {
            "id": sport.id,
            "name": sport.name
        }
        for sport in sports
    ]

    return jsonify(result), 200