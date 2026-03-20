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
    sports_data = data.get('sports', [])

    if not name:
        return jsonify({"error": "Ground name is required"}), 400

    ground = Ground(name=name, location=location)
    db.session.add(ground)
    db.session.commit()

    # ✅ FIXED LOOP (VERY IMPORTANT)
    for item in sports_data:
        sport_id = item.get('sport_id')
        price = item.get('price')

        sport = Sport.query.get(sport_id)
        if not sport or not price:
            continue

        mapping = GroundSport(
            ground_id=ground.id,
            sport_id=sport_id,
            price_per_hour=price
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
                    "name": sport.name,
                    "price_per_hour": m.price_per_hour   # ✅ ADD THIS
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