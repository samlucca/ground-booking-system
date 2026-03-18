from flask import Blueprint, request, jsonify
from app import db
from models import Ground, Sport, GroundSport

ground_bp = Blueprint('ground', __name__)

# ➤ Create Ground (MULTIPLE ALLOWED)
@ground_bp.route('/ground', methods=['POST'])
def create_ground():
    data = request.get_json()

    name = data.get('name')
    location = data.get('location')
    sport_ids = data.get('sport_ids', [])

    if not name:
        return jsonify({"error": "Ground name is required"}), 400

    # ✅ Create ground
    ground = Ground(name=name, location=location)
    db.session.add(ground)
    db.session.commit()

    # ✅ Link sports
    for sport_id in sport_ids:
        sport = Sport.query.get(sport_id)
        if not sport:
            continue  # skip invalid IDs

        mapping = GroundSport(
            ground_id=ground.id,
            sport_id=sport_id
        )
        db.session.add(mapping)

    db.session.commit()

    return jsonify({
        "message": "Ground created successfully",
        "ground_id": ground.id
    }), 201


# ➤ Get ALL Grounds
@ground_bp.route('/grounds', methods=['GET'])
def get_grounds():
    grounds = Ground.query.all()

    result = []

    for ground in grounds:
        mappings = GroundSport.query.filter_by(ground_id=ground.id).all()

        sports = []
        for m in mappings:
            sport = Sport.query.get(m.sport_id)
            if sport:
                sports.append({
                    "id": sport.id,
                    "name": sport.name
                })

        result.append({
            "id": ground.id,
            "name": ground.name,
            "location": ground.location,
            "sports": sports
        })

    return jsonify(result), 200


# ➤ Get Single Ground
@ground_bp.route('/ground/<ground_id>', methods=['GET'])
def get_single_ground(ground_id):
    ground = Ground.query.get(ground_id)

    if not ground:
        return jsonify({"error": "Ground not found"}), 404

    mappings = GroundSport.query.filter_by(ground_id=ground.id).all()

    sports = []
    for m in mappings:
        sport = Sport.query.get(m.sport_id)
        if sport:
            sports.append({
                "id": sport.id,
                "name": sport.name
            })

    return jsonify({
        "id": ground.id,
        "name": ground.name,
        "location": ground.location,
        "sports": sports
    }), 200