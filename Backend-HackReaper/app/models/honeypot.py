from datetime import datetime

from app.extensions import db


def utcnow():
    return datetime.utcnow()


class Honeypot(db.Model):
    __tablename__ = "honeypots"

    id = db.Column(db.Integer, primary_key=True)
    honeypot_key = db.Column(db.String(80), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=True)
    service_type = db.Column(db.String(80), nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    location = db.Column(db.String(120), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    events = db.relationship("AttackEvent", back_populates="honeypot", lazy="dynamic")
