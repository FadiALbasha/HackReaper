from datetime import datetime

from flask import jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import AlertGroup, AttackEvent
from app.services.auth import require_ingestion_auth
from app.services.realtime import publish_event
from . import api_bp


SEVERITY_MAP = {
    "critical": 5,
    "high": 4,
    "medium": 3,
    "moderate": 3,
    "low": 2,
    "info": 1,
    "informational": 1,
    "normal": 0,
}


def parse_datetime_value(value):
    if not value:
        return None

    if isinstance(value, datetime):
        return value

    if not isinstance(value, str):
        return None

    text = value.strip()
    if not text:
        return None

    if text.endswith("Z"):
        text = text[:-1] + "+00:00"

    try:
        parsed = datetime.fromisoformat(text)
        if parsed.tzinfo is not None:
            parsed = parsed.replace(tzinfo=None)
        return parsed
    except ValueError:
        return None


def normalize_label(value, default="UNKNOWN"):
    if value is None:
        return default

    text = str(value).strip()
    if not text:
        return default

    return text.upper().replace("-", "_").replace(" ", "_")


def severity_to_int(value, risk_score=None):
    if isinstance(value, int):
        return max(0, min(5, value))

    if isinstance(value, float):
        return max(0, min(5, int(value)))

    if value is not None:
        mapped = SEVERITY_MAP.get(str(value).strip().lower())
        if mapped is not None:
            return mapped

    try:
        score = int(risk_score) if risk_score is not None else 0
    except (TypeError, ValueError):
        score = 0

    if score >= 120:
        return 5
    if score >= 80:
        return 4
    if score >= 40:
        return 3
    if score > 0:
        return 2

    return 1


def extract_payload_fields(raw_payload):
    if isinstance(raw_payload, dict):
        method = raw_payload.get("method")
        path = raw_payload.get("path") or raw_payload.get("url") or raw_payload.get("uri")
        query_string = raw_payload.get("query_string") or raw_payload.get("query")
        user_agent = raw_payload.get("user_agent") or raw_payload.get("User-Agent")

        payload = (
            raw_payload.get("payload")
            or raw_payload.get("body")
            or raw_payload.get("data")
            or raw_payload.get("command")
            or raw_payload.get("input")
        )

        if payload is None:
            payload = str(raw_payload)

        return {
            "method": method,
            "path": path,
            "query_string": query_string,
            "user_agent": user_agent,
            "payload": str(payload) if payload is not None else None,
        }

    if raw_payload is None:
        return {
            "method": None,
            "path": None,
            "query_string": None,
            "user_agent": None,
            "payload": None,
        }

    return {
        "method": None,
        "path": None,
        "query_string": None,
        "user_agent": None,
        "payload": str(raw_payload),
    }


def serialize_attack_event(event: AttackEvent):
    return {
        "id": event.id,
        "event_uuid": event.event_uuid,
        "alert_group_id": event.alert_group_id,
        "honeypot_key": event.honeypot_key,
        "source_ip": event.source_ip,
        "source_port": event.source_port,
        "destination_port": event.destination_port,
        "protocol": event.protocol,
        "sensor_type": event.sensor_type,
        "event_style": event.event_style,
        "attack_type": event.attack_type,
        "risk_score": event.risk_score,
        "severity": event.severity,
        "method": event.method,
        "path": event.path,
        "query_string": event.query_string,
        "user_agent": event.user_agent,
        "payload": event.payload,
        "country": event.country,
        "city": event.city,
        "confidence": event.confidence,
        "created_at": event.created_at.isoformat() + "Z" if event.created_at else None,
        "received_at": event.received_at.isoformat() + "Z" if event.received_at else None,
        "raw_event": event.raw_event,
    }


def serialize_alert_group(group: AlertGroup, include_events=True):
    data = {
        "id": group.id,
        "group_id": group.group_id,
        "source_ip": group.source_ip,
        "geo_location": group.geo_location,
        "classification": group.classification,
        "total_events": group.total_events,
        "max_risk_score": group.max_risk_score,
        "first_seen": group.first_seen.isoformat() + "Z" if group.first_seen else None,
        "last_seen": group.last_seen.isoformat() + "Z" if group.last_seen else None,
        "created_at": group.created_at.isoformat() + "Z" if group.created_at else None,
        "updated_at": group.updated_at.isoformat() + "Z" if group.updated_at else None,
    }

    if include_events:
        data["events"] = [serialize_attack_event(event) for event in group.events]

    return data


def build_event_from_child(group: AlertGroup, child: dict, group_source_ip: str):
    raw_payload = child.get("raw_payload") or child.get("payload") or child.get("additional_technical_details")
    payload_fields = extract_payload_fields(raw_payload)

    critical_info = child.get("critical_info") if isinstance(child.get("critical_info"), dict) else {}

    timestamp = (
        child.get("timestamp")
        or critical_info.get("timestamp")
        or child.get("created_at")
        or child.get("time")
    )

    event_time = parse_datetime_value(timestamp) or datetime.utcnow()

    risk_score = child.get("risk_score")
    try:
        risk_score_int = int(risk_score) if risk_score is not None else None
    except (TypeError, ValueError):
        risk_score_int = None

    sensor_type = (
        child.get("sensor_type")
        or child.get("honeypot_type")
        or child.get("source")
        or "unknown"
    )

    event_style = (
        child.get("event_style")
        or child.get("event_type")
        or critical_info.get("event_type")
        or "AGGREGATED_ALERT"
    )

    attack_type = (
        child.get("attack_type")
        or child.get("classification")
        or child.get("threat_type")
        or event_style
    )

    protocol = (
        child.get("protocol")
        or critical_info.get("protocol")
        or ("SSH" if str(sensor_type).lower() == "ssh" else None)
        or ("HTTP" if str(sensor_type).lower() == "web" else None)
        or "TCP"
    )

    source_ip = child.get("source_ip") or critical_info.get("source_ip") or group_source_ip

    destination_port = (
        child.get("destination_port")
        or child.get("target_port")
        or critical_info.get("destination_port")
        or critical_info.get("target_port")
    )

    try:
        destination_port = int(destination_port) if destination_port is not None else None
    except (TypeError, ValueError):
        destination_port = None

    source_port = child.get("source_port") or critical_info.get("source_port")
    try:
        source_port = int(source_port) if source_port is not None else None
    except (TypeError, ValueError):
        source_port = None

    honeypot_key = (
        child.get("honeypot_id")
        or child.get("honeypot_key")
        or child.get("sensor_id")
        or sensor_type
        or "aggregation"
    )

    confidence = child.get("confidence")
    try:
        confidence = float(confidence) if confidence is not None else None
    except (TypeError, ValueError):
        confidence = None

    event = AttackEvent(
        alert_group=group,
        honeypot_key=str(honeypot_key),
        attack_type=normalize_label(attack_type),
        source_ip=str(source_ip),
        source_port=source_port,
        destination_port=destination_port,
        protocol=str(protocol).upper() if protocol else None,
        sensor_type=str(sensor_type).lower() if sensor_type else None,
        event_style=normalize_label(event_style),
        risk_score=risk_score_int,
        method=payload_fields["method"],
        path=payload_fields["path"] or critical_info.get("target"),
        query_string=payload_fields["query_string"],
        user_agent=child.get("user_agent") or payload_fields["user_agent"],
        payload=payload_fields["payload"] or child.get("threat_summary"),
        country=group.geo_location,
        confidence=confidence,
        severity=severity_to_int(child.get("severity"), risk_score_int),
        created_at=event_time,
        raw=child,
        raw_event=child,
    )

    return event


def normalize_groups_payload(data):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        if isinstance(data.get("groups"), list):
            return data["groups"]
        if isinstance(data.get("alerts"), list):
            return data["alerts"]
        if isinstance(data.get("items"), list):
            return data["items"]
        if "group_id" in data and "events" in data:
            return [data]

    raise ValueError("Expected a JSON array, a single group object, or {groups: [...]}.")


@api_bp.post("/alerts/groups")
@api_bp.post("/ingest/alerts/groups")
@require_ingestion_auth
def ingest_alert_groups():
    if not request.is_json:
        return jsonify({"error": "invalid_content_type", "message": "Content-Type must be application/json"}), 415

    data = request.get_json(silent=True)

    try:
        groups_data = normalize_groups_payload(data)
    except ValueError as exc:
        return jsonify({"error": "invalid_json", "message": str(exc)}), 400

    if len(groups_data) > 200:
        return jsonify({"error": "too_many_groups", "message": "Maximum group batch size is 200."}), 400

    stored_groups = []
    stored_events_count = 0
    errors = []

    try:
        for group_index, group_data in enumerate(groups_data):
            if not isinstance(group_data, dict):
                errors.append({"group_index": group_index, "message": "Group must be a JSON object."})
                continue

            source_ip = group_data.get("source_ip")
            if not source_ip:
                errors.append({"group_index": group_index, "message": "Missing source_ip."})
                continue

            group_id = group_data.get("group_id") or f"aggregation-{source_ip}"
            classification = group_data.get("classification") or group_data.get("severity") or "UNKNOWN"
            events_data = group_data.get("events") or []

            if not isinstance(events_data, list):
                errors.append({"group_index": group_index, "message": "events must be a list."})
                continue

            # If the same aggregation group is sent again, update it instead of duplicating it.
            group = AlertGroup.query.filter_by(group_id=str(group_id), source_ip=str(source_ip)).first()
            if group is None:
                group = AlertGroup(group_id=str(group_id), source_ip=str(source_ip))
                db.session.add(group)
            else:
                group.events.clear()

            group.geo_location = group_data.get("geo_location") or group_data.get("country")
            group.classification = normalize_label(classification)
            group.total_events = int(group_data.get("total_events") or len(events_data))
            group.raw_group = group_data

            max_risk = None
            first_seen = None
            last_seen = None

            for child in events_data:
                if not isinstance(child, dict):
                    continue

                event = build_event_from_child(group, child, str(source_ip))
                group.events.append(event)
                stored_events_count += 1

                if event.risk_score is not None:
                    max_risk = event.risk_score if max_risk is None else max(max_risk, event.risk_score)

                first_seen = event.created_at if first_seen is None else min(first_seen, event.created_at)
                last_seen = event.created_at if last_seen is None else max(last_seen, event.created_at)

            group.max_risk_score = max_risk
            group.first_seen = first_seen
            group.last_seen = last_seen

            stored_groups.append(group)

        if errors and not stored_groups:
            db.session.rollback()
            return jsonify({"error": "validation_error", "errors": errors}), 400

        db.session.commit()

        serialized_groups = [serialize_alert_group(group) for group in stored_groups]

        for group_json in serialized_groups:
            publish_event({
                "type": "alert_group",
                "group": group_json,
            })

        return jsonify({
            "message": "alert_groups_stored",
            "stored_groups": len(serialized_groups),
            "stored_events": stored_events_count,
            "errors": errors,
            "groups": serialized_groups,
        }), 201

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "database_error"}), 500


@api_bp.get("/alerts/groups")
def list_alert_groups():
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 25))
    except ValueError:
        return jsonify({"error": "invalid_pagination", "message": "page and per_page must be integers"}), 400

    if page < 1:
        return jsonify({"error": "invalid_pagination", "message": "page must be >= 1"}), 400

    if per_page < 1 or per_page > 100:
        return jsonify({"error": "invalid_pagination", "message": "per_page must be between 1 and 100"}), 400

    query = AlertGroup.query

    source_ip = request.args.get("source_ip")
    classification = request.args.get("classification")

    if source_ip:
        query = query.filter(AlertGroup.source_ip == source_ip)

    if classification:
        query = query.filter(AlertGroup.classification == normalize_label(classification))

    query = query.order_by(AlertGroup.created_at.desc(), AlertGroup.id.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "items": [serialize_alert_group(group, include_events=True) for group in pagination.items],
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages,
        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev,
    }), 200


@api_bp.get("/alerts/groups/<int:group_db_id>")
def get_alert_group(group_db_id: int):
    group = AlertGroup.query.get_or_404(group_db_id)
    return jsonify(serialize_alert_group(group, include_events=True)), 200
