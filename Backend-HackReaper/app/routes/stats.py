from datetime import datetime, timedelta

from flask import jsonify, request
from sqlalchemy import func, or_

from app.extensions import db
from app.models import AlertGroup, AttackEvent
from app.services.normalization import parse_datetime
from . import api_bp


def _time_window():
    last_hours = request.args.get("last_hours") or request.args.get("hours") or "24"
    start = request.args.get("start") or request.args.get("from")
    end = request.args.get("end") or request.args.get("to")

    if start or end:
        return parse_datetime(start), parse_datetime(end)

    try:
        hours = max(1, min(24 * 365, int(last_hours)))
    except ValueError:
        hours = 24

    return datetime.utcnow() - timedelta(hours=hours), None


def _time_filtered_group_query():
    query = AlertGroup.query
    start_dt, end_dt = _time_window()

    if start_dt:
        query = query.filter(AlertGroup.created_at >= start_dt)
    if end_dt:
        query = query.filter(AlertGroup.created_at <= end_dt)

    return query


def _time_filtered_attack_query():
    # Only attacks that belong to aggregation alert groups.
    query = AttackEvent.query.filter(AttackEvent.alert_group_id.isnot(None))
    start_dt, end_dt = _time_window()

    if start_dt:
        query = query.filter(AttackEvent.created_at >= start_dt)
    if end_dt:
        query = query.filter(AttackEvent.created_at <= end_dt)

    return query


def rows_to_list(rows, key_name="name"):
    return [{key_name: key, "count": count} for key, count in rows]


@api_bp.get("/stats/summary")
def stats_summary():
    group_scoped = _time_filtered_group_query().subquery()
    event_scoped = _time_filtered_attack_query().subquery()

    total_alert_groups = db.session.query(func.count(group_scoped.c.id)).scalar() or 0
    total_attack_events = db.session.query(func.count(event_scoped.c.id)).scalar() or 0

    high_severity_events = (
        db.session.query(func.count(event_scoped.c.id))
        .filter(event_scoped.c.severity >= 4)
        .scalar()
        or 0
    )

    high_risk_groups = (
        db.session.query(func.count(group_scoped.c.id))
        .filter(
            or_(
                group_scoped.c.classification.in_(["HIGH", "CRITICAL"]),
                group_scoped.c.max_risk_score >= 80,
            )
        )
        .scalar()
        or 0
    )

    unique_source_ips = (
        db.session.query(func.count(func.distinct(group_scoped.c.source_ip))).scalar()
        or 0
    )

    active_honeypots = (
        db.session.query(func.count(func.distinct(event_scoped.c.honeypot_key))).scalar()
        or 0
    )

    by_attack_type_rows = (
        db.session.query(event_scoped.c.attack_type, func.count(event_scoped.c.id))
        .group_by(event_scoped.c.attack_type)
        .order_by(func.count(event_scoped.c.id).desc(), event_scoped.c.attack_type.asc())
        .all()
    )

    by_sensor_type_rows = (
        db.session.query(event_scoped.c.sensor_type, func.count(event_scoped.c.id))
        .filter(event_scoped.c.sensor_type.isnot(None))
        .group_by(event_scoped.c.sensor_type)
        .order_by(func.count(event_scoped.c.id).desc(), event_scoped.c.sensor_type.asc())
        .all()
    )

    by_honeypot_rows = (
        db.session.query(event_scoped.c.honeypot_key, func.count(event_scoped.c.id))
        .group_by(event_scoped.c.honeypot_key)
        .order_by(func.count(event_scoped.c.id).desc(), event_scoped.c.honeypot_key.asc())
        .all()
    )

    top_source_ip_rows = (
        db.session.query(event_scoped.c.source_ip, func.count(event_scoped.c.id))
        .group_by(event_scoped.c.source_ip)
        .order_by(func.count(event_scoped.c.id).desc(), event_scoped.c.source_ip.asc())
        .limit(10)
        .all()
    )

    by_geo_rows = (
        db.session.query(group_scoped.c.geo_location, func.count(group_scoped.c.id))
        .filter(group_scoped.c.geo_location.isnot(None))
        .group_by(group_scoped.c.geo_location)
        .order_by(func.count(group_scoped.c.id).desc(), group_scoped.c.geo_location.asc())
        .limit(10)
        .all()
    )

    latest_events = (
        AttackEvent.query
        .filter(AttackEvent.alert_group_id.isnot(None))
        .order_by(AttackEvent.created_at.desc(), AttackEvent.id.desc())
        .limit(10)
        .all()
    )

    latest_groups = (
        AlertGroup.query
        .order_by(AlertGroup.created_at.desc(), AlertGroup.id.desc())
        .limit(10)
        .all()
    )

    from .alerts import serialize_attack_event, serialize_alert_group

    return jsonify({
        "total_alert_groups": total_alert_groups,
        "total_attack_events": total_attack_events,
        "high_risk_groups": high_risk_groups,
        "high_severity_events": high_severity_events,
        "unique_source_ips": unique_source_ips,
        "active_honeypots": active_honeypots,

        # Backward-compatible keys for the current dashboard.
        "total_events": total_attack_events,

        "by_attack_type": rows_to_list(by_attack_type_rows, "attack_type"),
        "by_sensor_type": rows_to_list(by_sensor_type_rows, "sensor_type"),
        "by_honeypot": rows_to_list(by_honeypot_rows, "honeypot_key"),
        "top_source_ips": rows_to_list(top_source_ip_rows, "source_ip"),

        # Keep old key name so current frontend does not break.
        "by_country": rows_to_list(by_geo_rows, "country"),
        "by_geo_location": rows_to_list(by_geo_rows, "geo_location"),

        "latest_events": [serialize_attack_event(event) for event in latest_events],
        "latest_groups": [serialize_alert_group(group, include_events=True) for group in latest_groups],
    }), 200


@api_bp.get("/stats/trends")
def attack_trends():
    hours = request.args.get("hours", "24")
    try:
        hours_int = max(1, min(24 * 30, int(hours)))
    except ValueError:
        hours_int = 24

    start_time = datetime.utcnow() - timedelta(hours=hours_int)

    # Only grouped aggregation attack events are counted.
    events = (
        AttackEvent.query
        .with_entities(AttackEvent.created_at, AttackEvent.attack_type)
        .filter(AttackEvent.alert_group_id.isnot(None))
        .filter(AttackEvent.created_at >= start_time)
        .order_by(AttackEvent.created_at.asc())
        .all()
    )

    bucket_counts: dict[str, dict[str, int]] = {}

    for created_at, attack_type in events:
        bucket = created_at.replace(minute=0, second=0, microsecond=0).isoformat() + "Z"
        bucket_counts.setdefault(bucket, {"total": 0})
        bucket_counts[bucket]["total"] += 1
        bucket_counts[bucket][attack_type] = bucket_counts[bucket].get(attack_type, 0) + 1

    return jsonify({
        "hours": hours_int,
        "buckets": [
            {"timestamp": bucket, **counts}
            for bucket, counts in sorted(bucket_counts.items())
        ],
    }), 200


@api_bp.get("/honeypots")
def list_honeypots():
    # In aggregation mode, sensor identity comes from attack_events.honeypot_key
    # and attack_events.sensor_type.
    rows = (
        db.session.query(
            AttackEvent.honeypot_key,
            AttackEvent.sensor_type,
            func.count(AttackEvent.id).label("event_count"),
            func.max(AttackEvent.created_at).label("last_seen"),
        )
        .filter(AttackEvent.alert_group_id.isnot(None))
        .group_by(AttackEvent.honeypot_key, AttackEvent.sensor_type)
        .order_by(func.count(AttackEvent.id).desc(), AttackEvent.honeypot_key.asc())
        .all()
    )

    return jsonify({
        "items": [
            {
                "honeypot_key": honeypot_key,
                "name": honeypot_key,
                "service_type": sensor_type,
                "ip_address": None,
                "event_count": event_count,
                "last_seen": last_seen.isoformat() + "Z" if last_seen else None,
            }
            for honeypot_key, sensor_type, event_count, last_seen in rows
        ]
    }), 200
