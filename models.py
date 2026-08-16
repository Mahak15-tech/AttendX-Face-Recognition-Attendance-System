from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class AdminUser(UserMixin, db.Model):
    __tablename__ = "admin_users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(255),
        nullable=False
    )

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="user"
    )
    
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(
            self.password_hash,
            raw_password
        )


class Person(db.Model):
    __tablename__ = "people"
    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    department = db.Column(db.String(255), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)

    logs = db.relationship("AttendanceLog", backref="person", cascade="all, delete-orphan")

    face_embeddings = db.relationship(
    "FaceEmbedding",
    backref="person",
    cascade="all, delete-orphan"
)
class FaceEmbedding(db.Model):
    __tablename__ = "face_embeddings"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    person_id = db.Column(
        db.String(50),
        db.ForeignKey("people.id"),
        nullable=False
    )

    embedding = db.Column(
        db.LargeBinary,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

class AttendanceLog(db.Model):
    __tablename__ = "attendance_logs"
    id = db.Column(db.Integer, primary_key=True)
    person_id = db.Column(db.String(50), db.ForeignKey("people.id"), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    time = db.Column(db.Time, nullable=False, default=lambda: datetime.now().time())
    status = db.Column(db.String(20), nullable=False)  # "Present" | "Late"
    confidence = db.Column(db.Float)

    __table_args__ = (db.UniqueConstraint("person_id", "date", name="uix_person_day"),)


class Settings(db.Model):
    __tablename__ = "settings"
    id = db.Column(db.Integer, primary_key=True, default=1)
    sensitivity = db.Column(db.Integer, default=65)
    late_cutoff = db.Column(db.String(5), default="09:15")
    sound_on_match = db.Column(db.Boolean, default=False)
    camera_source = db.Column(db.String(100), default="Built-in webcam")
    weekly_email = db.Column(db.Boolean, default=True)

    @staticmethod
    def get():
        settings = Settings.query.get(1)
        if settings is None:
            settings = Settings(id=1)
            db.session.add(settings)
            db.session.commit()
        return settings
