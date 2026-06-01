from datetime import datetime
from uuid import uuid4

from app.extensions import db


def utcnow():
    return datetime.utcnow()


class AlertGroup(db.Model):
    __tablename__ = "alert_groups"

    id = db.Column(db.Integer, primary_key=True)

    # group_id comes from the aggregation server
    group_id = db.Column(db.String(120), nullable=False, index=True)

    # attacker / group-level info
    source_ip = db.Column(db.String(45), nullable=False, index=True)
    geo_location = db.Column(db.String(120), nullable=True)
    classification = db.Column(db.String(40), nullable=True, index=True)

    total_events = db.Column(db.Integer, nullable=False, default=0)
    max_risk_score = db.Column(db.Integer, nullable=True)

    first_seen = db.Column(db.DateTime, nullable=True, index=True)
    last_seen = db.Column(db.DateTime, nullable=True, index=True)

    # store original group from aggregation server for traceability
    raw_group = db.Column(db.JSON, nullable=True)

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    events = db.relationship(
        "AttackEvent",
        back_populates="alert_group",
        cascade="all, delete-orphan",
        lazy="select",
    )

    __table_args__ = (
        db.Index("ix_alert_groups_source_classification", "source_ip", "classification"),
        db.Index("ix_alert_groups_group_source", "group_id", "source_ip"),
    )
