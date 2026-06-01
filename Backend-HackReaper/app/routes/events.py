from datetime import datetime, timedelta

from flask import jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import AttackEvent
from app.services.auth import require_ingestion_auth
from app.services.normalization import normalize_event, parse_datetime
from app.services.realtime import publish_event
from . import api_bp


def serialize_event(event: AttackEvent) -> dict:
    return {
        "id": event.id,
        "event_uuid": event.event_uuid,
        "honeypot_id": event.honeypot_id,
        "honeypot_key": event.honeypot_key,
        "attack_type_id": event.attack_type_id,
        "attack_type": event.attack_type,
        "source_ip": event.source_ip,
        "source_port": event.source_port,
        "destination_port": event.destination_port,
        "protocol": event.protocol,
        "method": event.method,
        "path": event.path,
        "query_string": event.query_string,
        "user_agent": event.user_agent,
        "payload": event.payload,
        "country": event.country,
        "city": event.city,
        "latitude": event.latitude,
        "longitude": event.longitude,
        "confidence": event.confidence,
        "severity": event.severity,
        "created_at": event.created_at.isoformat() + "Z" if event.created_at else None,
        "received_at": event.received_at.isoformat() + "Z" if event.received_at else None,
        "raw": event.raw,
    }


def parse_pagination():
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 25))
    except ValueError:
        return None, None, ({"error": "invalid_pagination", "message": "page and per_page must be integers"}, 400)

    if page < 1:
        return None, None, ({"error": "invalid_pagination", "message": "page must be >= 1"}, 400)
    if per_page < 1 or per_page > 200:
        return None, None, ({"error": "invalid_pagination", "message": "per_page must be between 1 and 200"}, 400)
    return page, per_page, None


def apply_event_filters(query):
    attack_type = request.args.get("attack_type")
    source_ip = request.args.get("source_ip")
    honeypot_key = request.args.get("honeypot_key") or request.args.get("honeypot_id")
    country = request.args.get("country")
    severity_min = request.args.get("severity_min")
    search = request.args.get("search")
    start = request.args.get("start") or request.args.get("from")
    end = request.args.get("end") or request.args.get("to")
    last_hours = request.args.get("last_hours")

    if attack_type:
        query = query.filter(AttackEvent.attack_type == attack_type.upper().replace("-", "_").replace(" ", "_"))
    if source_ip:
        query = query.filter(AttackEvent.source_ip == source_ip)
    if honeypot_key:
        query = query.filter(AttackEvent.honeypot_key == honeypot_key)
    if country:
        query = query.filter(AttackEvent.country == country)
    if severity_min:
        try:
            query = query.filter(AttackEvent.severity >= int(severity_min))
        except ValueError:
            pass
    if search:
        like = f"%{search}%"
        query = query.filter(
            db.or_(
                AttackEvent.path.ilike(like),
                AttackEvent.payload.ilike(like),
                AttackEvent.user_agent.ilike(like),
                AttackEvent.source_ip.ilike(like),
            )
        )
    if last_hours:
        try:
            hours = max(1, min(24 * 30, int(last_hours)))
            query = query.filter(AttackEvent.created_at >= datetime.utcnow() - timedelta(hours=hours))
        except ValueError:
            pass
    else:
        start_dt = parse_datetime(start)
        end_dt = parse_datetime(end)
        if start_dt:
            query = query.filter(AttackEvent.created_at >= start_dt)
        if end_dt:
            query = query.filter(AttackEvent.created_at <= end_dt)

    return query


@api_bp.post("/events")
@require_ingestion_auth
def create_event():
    if not request.is_json:
        return jsonify({"error": "invalid_content_type", "message": "Content-Type must be application/json"}), 415

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "invalid_json", "message": "Expected a JSON object."}), 400

    try:
        event = normalize_event(data)
        db.session.add(event)
        db.session.commit()
        serialized = serialize_event(event)
        publish_event(serialized)
        return jsonify({"message": "stored", "id": event.id, "event_uuid": event.event_uuid, "event": serialized}), 201
    except ValueError as exc:
        db.session.rollback()
        return jsonify({"error": "validation_error", "message": str(exc)}), 400
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "database_error"}), 500


@api_bp.post("/events/bulk")
@require_ingestion_auth
def create_events_bulk():
    if not request.is_json:
        return jsonify({"error": "invalid_content_type", "message": "Content-Type must be application/json"}), 415

    data = request.get_json(silent=True)
    events_data = data.get("events") if isinstance(data, dict) else data
    if not isinstance(events_data, list):
        return jsonify({"error": "invalid_json", "message": "Expected a JSON array or {events: [...]} object."}), 400
    if len(events_data) > 500:
        return jsonify({"error": "too_many_events", "message": "Maximum bulk size is 500 events."}), 400

    stored_events = []
    errors = []
    try:
        for index, item in enumerate(events_data):
            try:
                event = normalize_event(item)
                db.session.add(event)
                stored_events.append(event)
            except ValueError as exc:
                errors.append({"index": index, "message": str(exc)})
        if errors and not stored_events:
            db.session.rollback()
            return jsonify({"error": "validation_error", "errors": errors}), 400

        db.session.commit()
        serialized = [serialize_event(event) for event in stored_events]
        for event_json in serialized:
            publish_event(event_json)
        return jsonify({"message": "stored", "stored": len(serialized), "errors": errors, "events": serialized}), 201
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "database_error"}), 500


@api_bp.get("/events")
def list_events():
    page, per_page, error = parse_pagination()
    if error:
        body, status = error
        return jsonify(body), status

    sort = request.args.get("sort", "created_at")
    order = request.args.get("order", "desc")
    sort_column = {
        "created_at": AttackEvent.created_at,
        "received_at": AttackEvent.received_at,
        "severity": AttackEvent.severity,
        "confidence": AttackEvent.confidence,
        "id": AttackEvent.id,
    }.get(sort, AttackEvent.created_at)

    query = apply_event_filters(AttackEvent.query)
    if order == "asc":
        query = query.order_by(sort_column.asc(), AttackEvent.id.asc())
    else:
        query = query.order_by(sort_column.desc(), AttackEvent.id.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "items": [serialize_event(event) for event in pagination.items],
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages,
        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev,
    }), 200


@api_bp.get("/events/<int:event_id>")
def get_event(event_id: int):
    event = AttackEvent.query.get_or_404(event_id)
    return jsonify(serialize_event(event)), 200
