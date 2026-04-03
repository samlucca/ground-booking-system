from extensions import db
import uuid


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

    
class Ground(db.Model):
    __tablename__ = 'grounds'

    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200))

    sports = db.relationship('GroundSport', backref='ground', lazy=True)


class Sport(db.Model):
    __tablename__ = 'sports'

    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(50), nullable=False)


class GroundSport(db.Model):
    __tablename__ = 'ground_sports'

    id = db.Column(db.Integer, primary_key=True)
    ground_id = db.Column(db.String, db.ForeignKey('grounds.id'), nullable=False)
    sport_id = db.Column(db.String, db.ForeignKey('sports.id'), nullable=False)

    price_per_hour = db.Column(db.Integer, nullable=False)


class Booking(db.Model):
    __tablename__ = 'bookings'

    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_name = db.Column(db.String(100), nullable=False)

    ground_id = db.Column(db.String, db.ForeignKey('grounds.id'), nullable=False)
    sport_id = db.Column(db.String, db.ForeignKey('sports.id'), nullable=False)

    booking_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)

    ground = db.relationship('Ground')
    sport = db.relationship('Sport')