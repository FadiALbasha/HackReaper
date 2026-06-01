from datetime import datetime

from app.extensions import db


def utcnow():
    return datetime.utcnow()


class AttackType(db.Model):
    __tablename__ = "attack_types"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(64), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    severity_default = db.Column(db.Integer, nullable=False, default=1)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    events = db.relationship("AttackEvent", back_populates="attack_type_ref", lazy="dynamic")
