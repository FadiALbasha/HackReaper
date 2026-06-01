from datetime import datetime
from uuid import uuid4

from app.extensions import db


def utcnow():
    return datetime.utcnow()


class AttackEvent(db.Model):
    __tablename__ = "attack_events"

    id = db.Column(db.Integer, primary_key=True)
    event_uuid = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid4()), index=True)

    # Optional relationship to an aggregated alert group
    alert_group_id = db.Column(db.Integer, db.ForeignKey("alert_groups.id"), nullable=True, index=True)

    honeypot_id = db.Column(db.Integer, db.ForeignKey("honeypots.id"), nullable=True, index=True)
    honeypot_key = db.Column(db.String(80), nullable=False, index=True)

    attack_type_id = db.Column(db.Integer, db.ForeignKey("attack_types.id"), nullable=True, index=True)
    attack_type = db.Column(db.String(64), nullable=False, index=True)

    source_ip = db.Column(db.String(45), nullable=False, index=True)
    source_port = db.Column(db.Integer, nullable=True)
    destination_port = db.Column(db.Integer, nullable=True)
    protocol = db.Column(db.String(16), nullable=True, default="HTTP")

    # Fields useful for aggregation output
    sensor_type = db.Column(db.String(40), nullable=True, index=True)      # web / ssh / network
    event_style = db.Column(db.String(120), nullable=True, index=True)    # APP_LAYER_INJECTION_ALERT, etc.
    risk_score = db.Column(db.Integer, nullable=True, index=True)

    method = db.Column(db.String(12), nullable=True)
    path = db.Column(db.String(512), nullable=True)
    query_string = db.Column(db.Text, nullable=True)
    user_agent = db.Column(db.Text, nullable=True)
    payload = db.Column(db.Text, nullable=True)

    country = db.Column(db.String(80), nullable=True, index=True)
    city = db.Column(db.String(120), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

    confidence = db.Column(db.Float, nullable=True)
    severity = db.Column(db.Integer, nullable=False, default=1, index=True)

    # created_at = when the honeypot/ingestion/aggregation layer says the event happened.
    # received_at = when the backend stored the event.
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False, index=True)
    received_at = db.Column(db.DateTime, default=utcnow, nullable=False, index=True)

    # raw = original single event format
    # raw_event = original child event from aggregation group
    raw = db.Column(db.JSON, nullable=True)
    raw_event = db.Column(db.JSON, nullable=True)

    alert_group = db.relationship("AlertGroup", back_populates="events")
    honeypot = db.relationship("Honeypot", back_populates="events")
    attack_type_ref = db.relationship("AttackType", back_populates="events")

    __table_args__ = (
        db.Index("ix_attack_events_created_type", "created_at", "attack_type"),
        db.Index("ix_attack_events_created_honeypot", "created_at", "honeypot_key"),
        db.Index("ix_attack_events_created_source", "created_at", "source_ip"),
        db.Index("ix_attack_events_group_created", "alert_group_id", "created_at"),
        db.Index("ix_attack_events_sensor_type", "sensor_type", "attack_type"),
    )
