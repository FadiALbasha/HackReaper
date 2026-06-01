from __future__ import annotations

from datetime import datetime
from typing import Any

from app.extensions import db
from app.models import AttackEvent, AttackType, Honeypot


ALIASES = {
    "honeypot_key": ["honeypot_key", "honeypot_id", "honeypot", "sensor_id", "node_id", "sensor"],
    "honeypot_name": ["honeypot_name", "sensor_name", "node_name"],
    "service_type": ["service_type", "service", "honeypot_type"],
    "source_ip": ["source_ip", "src_ip", "attacker_ip", "ip", "remote_addr", "remote_ip"],
    "source_port": ["source_port", "src_port", "remote_port"],
    "destination_port": ["destination_port", "dst_port", "port"],
    "protocol": ["protocol", "scheme"],
    "attack_type": ["attack_type", "classification", "label", "threat_type", "type"],
    "method": ["method", "http_method"],
    "path": ["path", "url_path", "endpoint", "uri"],
    "query_string": ["query_string", "query", "url_query"],
    "payload": ["payload", "body", "raw_payload", "request_body"],
    "user_agent": ["user_agent", "ua"],
    "confidence": ["confidence", "score", "ml_confidence"],
    "severity": ["severity", "risk", "risk_score"],
    "country": ["country", "geo_country"],
    "city": ["city", "geo_city"],
    "latitude": ["latitude", "lat"],
    "longitude": ["longitude", "lon", "lng"],
    "created_at": ["created_at", "timestamp", "time", "event_time", "detected_at"],
}

DEFAULT_ATTACK_TYPES = {
    "SQLI": ("SQL Injection", 5),
    "XSS": ("Cross-Site Scripting", 4),
    "BRUTE_FORCE": ("Brute Force", 4),
    "PORT_SCAN": ("Port Scan", 3),
    "PATH_TRAVERSAL": ("Path Traversal", 5),
    "COMMAND_INJECTION": ("Command Injection", 5),
    "MALWARE": ("Malware", 5),
    "UNKNOWN": ("Unknown", 1),
}


def first_present(data: dict[str, Any], keys: list[str], default: Any = None) -> Any:
    for key in keys:
        value = data.get(key)
        if value is not None and value != "":
            return value
    return default


def normalize_attack_code(value: Any) -> str:
    text = str(value or "UNKNOWN").strip().upper().replace("-", "_").replace(" ", "_")
    aliases = {
        "SQL": "SQLI",
        "SQL_INJECTION": "SQLI",
        "SQLI": "SQLI",
        "CROSS_SITE_SCRIPTING": "XSS",
        "BRUTEFORCE": "BRUTE_FORCE",
        "BRUTE_FORCE_LOGIN": "BRUTE_FORCE",
        "FAILED_LOGIN": "BRUTE_FORCE",
        "DIR_TRAVERSAL": "PATH_TRAVERSAL",
        "LFI": "PATH_TRAVERSAL",
        "RFI": "PATH_TRAVERSAL",
        "CMD_INJECTION": "COMMAND_INJECTION",
        "COMMAND_EXECUTION": "COMMAND_INJECTION",
    }
    return aliases.get(text, text[:64] or "UNKNOWN")


def to_int(value: Any, default: int | None = None) -> int | None:
    try:
        if value is None or value == "":
            return default
        return int(float(value))
    except (TypeError, ValueError):
        return default


def to_float(value: Any, default: float | None = None) -> float | None:
    try:
        if value is None or value == "":
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def clamp(value: int | None, minimum: int, maximum: int, default: int) -> int:
    if value is None:
        return default
    return max(minimum, min(maximum, value))


def parse_datetime(value: Any) -> datetime | None:
    if not value:
        return None
    if isinstance(value, datetime):
        return value.replace(tzinfo=None)
    if isinstance(value, (int, float)):
        try:
            return datetime.utcfromtimestamp(float(value))
        except (TypeError, ValueError, OSError):
            return None
    text = str(value).strip()
    if not text:
        return None
    try:
        # Supports ISO-8601 from Python, with common trailing Z support.
        return datetime.fromisoformat(text.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def bounded_text(value: Any, max_length: int) -> str | None:
    if value is None:
        return None
    text = str(value)
    if len(text) > max_length:
        return text[:max_length]
    return text


def get_or_create_honeypot(data: dict[str, Any]) -> Honeypot:
    honeypot_key = bounded_text(first_present(data, ALIASES["honeypot_key"], "unknown-honeypot"), 80)
    honeypot = Honeypot.query.filter_by(honeypot_key=honeypot_key).first()
    if honeypot:
        return honeypot

    honeypot = Honeypot(
        honeypot_key=honeypot_key,
        name=bounded_text(first_present(data, ALIASES["honeypot_name"], honeypot_key), 120),
        service_type=bounded_text(first_present(data, ALIASES["service_type"]), 80),
        ip_address=bounded_text(data.get("honeypot_ip") or data.get("sensor_ip"), 45),
        location=bounded_text(data.get("honeypot_location") or data.get("location"), 120),
    )
    db.session.add(honeypot)
    db.session.flush()
    return honeypot


def get_or_create_attack_type(code: str) -> AttackType:
    attack_type = AttackType.query.filter_by(code=code).first()
    if attack_type:
        return attack_type

    default_name, default_severity = DEFAULT_ATTACK_TYPES.get(code, (code.replace("_", " ").title(), 2))
    attack_type = AttackType(code=code, name=default_name, severity_default=default_severity)
    db.session.add(attack_type)
    db.session.flush()
    return attack_type


def normalize_event(data: dict[str, Any]) -> AttackEvent:
    if not isinstance(data, dict):
        raise ValueError("Event payload must be a JSON object.")

    source_ip = bounded_text(first_present(data, ALIASES["source_ip"]), 45)
    if not source_ip:
        raise ValueError("source_ip is required. Accepted aliases: source_ip, src_ip, attacker_ip, ip, remote_addr.")

    honeypot = get_or_create_honeypot(data)
    attack_code = normalize_attack_code(first_present(data, ALIASES["attack_type"], "UNKNOWN"))
    attack_type = get_or_create_attack_type(attack_code)

    severity = clamp(
        to_int(first_present(data, ALIASES["severity"]), attack_type.severity_default),
        1,
        5,
        attack_type.severity_default,
    )

    confidence = to_float(first_present(data, ALIASES["confidence"]), None)
    if confidence is not None:
        confidence = max(0.0, min(1.0, confidence))

    geo = data.get("geo") if isinstance(data.get("geo"), dict) else {}
    country = first_present(data, ALIASES["country"], geo.get("country"))
    city = first_present(data, ALIASES["city"], geo.get("city"))
    latitude = first_present(data, ALIASES["latitude"], geo.get("latitude") or geo.get("lat"))
    longitude = first_present(data, ALIASES["longitude"], geo.get("longitude") or geo.get("lon") or geo.get("lng"))

    headers = data.get("headers") if isinstance(data.get("headers"), dict) else {}
    user_agent = first_present(data, ALIASES["user_agent"], headers.get("User-Agent") or headers.get("user-agent"))

    return AttackEvent(
        honeypot_id=honeypot.id,
        honeypot_key=honeypot.honeypot_key,
        attack_type_id=attack_type.id,
        attack_type=attack_type.code,
        source_ip=source_ip,
        source_port=to_int(first_present(data, ALIASES["source_port"])),
        destination_port=to_int(first_present(data, ALIASES["destination_port"])),
        protocol=bounded_text(first_present(data, ALIASES["protocol"], "HTTP"), 16),
        method=bounded_text(first_present(data, ALIASES["method"]), 12),
        path=bounded_text(first_present(data, ALIASES["path"]), 512),
        query_string=bounded_text(first_present(data, ALIASES["query_string"]), 4096),
        user_agent=bounded_text(user_agent, 2048),
        payload=bounded_text(first_present(data, ALIASES["payload"]), 65535),
        country=bounded_text(country, 80),
        city=bounded_text(city, 120),
        latitude=to_float(latitude),
        longitude=to_float(longitude),
        confidence=confidence,
        severity=severity,
        created_at=parse_datetime(first_present(data, ALIASES["created_at"])) or datetime.utcnow(),
        raw=data,
    )
