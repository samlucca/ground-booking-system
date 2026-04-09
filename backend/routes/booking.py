from flask import Blueprint, request, jsonify
from extensions import db
from models import Booking, GroundSport
from datetime import datetime, time, timedelta, date
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

booking_bp = Blueprint('booking', __name__)


# ➤ Create Booking
@booking_bp.route('/book', methods=['POST'])
@jwt_required()
def create_booking():
    data = request.get_json()
    user_id = get_jwt_identity()

    ground_id = data.get('ground_id')
    sport_id = data.get('sport_id')
    booking_date = data.get('booking_date')
    start_time = data.get('start_time')
    end_time = data.get('end_time')

    if not all([ground_id, sport_id, booking_date, start_time, end_time]):
        return jsonify({"error": "All fields are required"}), 400

    # Convert
    booking_date = datetime.strptime(booking_date, "%Y-%m-%d").date()
    start_time = datetime.strptime(start_time, "%H:%M").time()
    end_time = datetime.strptime(end_time, "%H:%M").time()

    # Validations
    if start_time >= end_time:
        return jsonify({"error": "Invalid time range"}), 400

    if booking_date < date.today():
        return jsonify({"error": "Cannot book past dates"}), 400

    # Overlap check
    existing = Booking.query.filter(
        Booking.ground_id == ground_id,
        Booking.booking_date == booking_date,
        Booking.start_time < end_time,
        Booking.end_time > start_time
    ).first()

    if existing:
        return jsonify({"error": "Slot already booked"}), 400

    # Mapping check
    mapping = GroundSport.query.filter_by(
        ground_id=ground_id,
        sport_id=sport_id
    ).first()

    if not mapping:
        return jsonify({"error": "Sport not available on this ground"}), 400

    # Cost calculation
    duration = (
        datetime.combine(date.today(), end_time) -
        datetime.combine(date.today(), start_time)
    ).seconds / 3600

    total_cost = duration * mapping.price_per_hour

    booking = Booking(
        user_id=user_id,
        ground_id=ground_id,
        sport_id=sport_id,
        booking_date=booking_date,
        start_time=start_time,
        end_time=end_time,
        total_cost=total_cost
    )

    db.session.add(booking)
    db.session.commit()

    return jsonify({
        "message": "Booking successful",
        "booking": {
            "id": booking.id,
            "user_id": booking.user_id,
            "ground_name": booking.ground.name,
            "sport_name": booking.sport.name,
            "date": str(booking.booking_date),
            "start": str(booking.start_time),
            "end": str(booking.end_time),
            "price_per_hour": mapping.price_per_hour,
            "total_cost": total_cost
        }
    }), 201


# ➤ Get All Bookings (ADMIN ONLY + FILTERS)
@booking_bp.route('/bookings', methods=['GET'])
@jwt_required()
def get_bookings():
    claims = get_jwt()

    if claims.get("role") != "admin":
        return jsonify({"error": "Admin access required"}), 403

    query = Booking.query

    # ✅ Filters
    date_param = request.args.get('date')
    ground_id = request.args.get('ground_id')

    if date_param:
        query = query.filter_by(
            booking_date=datetime.strptime(date_param, "%Y-%m-%d").date()
        )

    if ground_id:
        query = query.filter_by(ground_id=ground_id)

    bookings = query.all()

    result = []
    for b in bookings:
        result.append({
            "id": b.id,
            "user_id": b.user_id,
            "ground_name": b.ground.name,
            "sport_name": b.sport.name,
            "date": str(b.booking_date),
            "start": str(b.start_time),
            "end": str(b.end_time),
            "total_cost": b.total_cost
        })

    return jsonify(result), 200


# ➤ Check Availability
@booking_bp.route('/availability', methods=['GET'])
def check_availability():
    ground_id = request.args.get('ground_id')
    date_param = request.args.get('date')

    if not ground_id or not date_param:
        return jsonify({"error": "ground_id and date required"}), 400

    date_obj = datetime.strptime(date_param, "%Y-%m-%d").date()

    bookings = Booking.query.filter_by(
        ground_id=ground_id,
        booking_date=date_obj
    ).all()

    booked = [(b.start_time, b.end_time) for b in bookings]

    start_day = time(6, 0)
    end_day = time(22, 0)

    current = datetime.combine(date_obj, start_day)
    end = datetime.combine(date_obj, end_day)

    available = []

    while current < end:
        next_slot = current + timedelta(hours=1)

        overlap = any(
            current.time() < b_end and next_slot.time() > b_start
            for b_start, b_end in booked
        )

        if not overlap:
            available.append({
                "start_time": str(current.time()),
                "end_time": str(next_slot.time())
            })

        current = next_slot

    return jsonify({
        "booked_slots": [
            {"start_time": str(b[0]), "end_time": str(b[1])}
            for b in booked
        ],
        "available_slots": available
    })


# ➤ Get My Bookings (SECURE)
@booking_bp.route('/my-bookings', methods=['GET'])
@jwt_required()
def get_my_bookings():
    user_id = get_jwt_identity()

    bookings = Booking.query.filter_by(user_id=user_id).all()

    result = []
    for b in bookings:
        result.append({
            "ground_name": b.ground.name,
            "sport_name": b.sport.name,
            "date": str(b.booking_date),
            "start": str(b.start_time),
            "end": str(b.end_time),
            "total_cost": b.total_cost
        })

    return jsonify(result)


# ➤ Cancel Booking (OWNER OR ADMIN)
@booking_bp.route('/cancel/<booking_id>', methods=['DELETE'])
@jwt_required()
def cancel_booking(booking_id):
    user_id = get_jwt_identity()
    claims = get_jwt()

    booking = Booking.query.get(booking_id)

    if not booking:
        return jsonify({"error": "Booking not found"}), 404

    if booking.user_id != user_id and claims.get("role") != "admin":
        return jsonify({"error": "Not authorized"}), 403

    db.session.delete(booking)
    db.session.commit()

    return jsonify({"message": "Booking cancelled successfully"})