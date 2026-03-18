from flask import Blueprint, request, jsonify
from app import db
from models import Sport

sports_bp = Blueprint('sports', __name__)

# ➤ Add Sport
@sports_bp.route('/sports', methods=['POST'])
def add_sport():
    data = request.get_json()

    name = data.get('name')

    if not name:
        return jsonify({"error": "Sport name is required"}), 400

    # Check if already exists
    existing = Sport.query.filter_by(name=name).first()
    if existing:
        return jsonify({"error": "Sport already exists"}), 400

    sport = Sport(name=name)
    db.session.add(sport)
    db.session.commit()

    return jsonify({
        "message": "Sport added successfully",
        "sport": {"id": sport.id, "name": sport.name}
    }), 201


# ➤ Get All Sports
@sports_bp.route('/sports', methods=['GET'])
def get_sports():
    sports = Sport.query.all()

    result = []
    for sport in sports:
        result.append({
            "id": sport.id,
            "name": sport.name
        })

    return jsonify(result), 200