import csv
import random
from datetime import datetime, timedelta, timezone


# Same company/honeypot network range.
# These represent normal internal clients/users.
NORMAL_SOURCE_IPS = [
    "172.20.0.60",
    "172.20.0.61",
    "172.20.0.62",
    "172.20.0.63",
    "172.20.0.64",
    "172.20.0.65",
    "172.20.0.66",
]


TARGETS = {
    "web": {
        "destination_ip": "172.20.0.3",
        "destination_port": 8080,
        "name": "web-honeypot",
    },
    "ssh": {
        "destination_ip": "172.20.0.4",
        "destination_port": 22,
        "name": "ssh-honeypot",
    },
    "network": {
        "destination_ip": "172.20.0.0/24",
        "destination_port": None,
        "name": "company-network",
    },
}


NORMAL_WEB_REQUESTS = [
    {
        "method": "GET",
        "path": "/",
        "payload": "",
        "user_agent": "Mozilla/5.0",
    },
    {
        "method": "GET",
        "path": "/home",
        "payload": "",
        "user_agent": "Chrome/120.0",
    },
    {
        "method": "GET",
        "path": "/about",
        "payload": "",
        "user_agent": "Firefox/121.0",
    },
    {
        "method": "GET",
        "path": "/products",
        "payload": "page=1",
        "user_agent": "Mozilla/5.0",
    },
    {
        "method": "GET",
        "path": "/search",
        "payload": "q=laptop",
        "user_agent": "Chrome/120.0",
    },
    {
        "method": "POST",
        "path": "/login",
        "payload": "username=student&password=test123",
        "user_agent": "Mozilla/5.0",
    },
    {
        "method": "GET",
        "path": "/static/app.css",
        "payload": "",
        "user_agent": "Mozilla/5.0",
    },
    {
        "method": "GET",
        "path": "/static/main.js",
        "payload": "",
        "user_agent": "Mozilla/5.0",
    },
]


NORMAL_SSH_EVENTS = [
    {
        "event_type": "SSH_CONNECTION_ATTEMPT",
        "payload": "normal ssh handshake attempt",
    },
    {
        "event_type": "SSH_AUTH_PROMPT",
        "payload": "username prompt displayed",
    },
    {
        "event_type": "SSH_SESSION_CLOSED",
        "payload": "client disconnected without brute force pattern",
    },
]


NORMAL_NETWORK_EVENTS = [
    {
        "event_type": "DNS_QUERY",
        "payload": "normal DNS lookup",
        "protocol": "UDP",
        "destination_port": 53,
    },
    {
        "event_type": "HTTP_REQUEST",
        "payload": "normal HTTP request",
        "protocol": "TCP",
        "destination_port": 80,
    },
    {
        "event_type": "HTTPS_REQUEST",
        "payload": "normal HTTPS request",
        "protocol": "TCP",
        "destination_port": 443,
    },
]


def random_timestamp():
    return (
        datetime.now(timezone.utc)
        - timedelta(
            hours=random.randint(0, 72),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59),
        )
    ).isoformat().replace("+00:00", "Z")


def generate_web_log():
    req = random.choice(NORMAL_WEB_REQUESTS)
    source_ip = random.choice(NORMAL_SOURCE_IPS)

    return {
        "timestamp": random_timestamp(),
        "label": "NORMAL",
        "is_attack": 0,
        "sensor_type": "web",
        "source_ip": source_ip,
        "destination_ip": TARGETS["web"]["destination_ip"],
        "destination_port": TARGETS["web"]["destination_port"],
        "protocol": "HTTP",
        "method": req["method"],
        "path": req["path"],
        "payload": req["payload"],
        "user_agent": req["user_agent"],
        "event_style": "NORMAL_WEB_REQUEST",
        "attack_type": "NORMAL",
        "severity": 0,
        "risk_score": 0,
        "confidence": 1.0,
        "target_service": TARGETS["web"]["name"],
    }


def generate_ssh_log():
    event = random.choice(NORMAL_SSH_EVENTS)
    source_ip = random.choice(NORMAL_SOURCE_IPS)

    return {
        "timestamp": random_timestamp(),
        "label": "NORMAL",
        "is_attack": 0,
        "sensor_type": "ssh",
        "source_ip": source_ip,
        "destination_ip": TARGETS["ssh"]["destination_ip"],
        "destination_port": TARGETS["ssh"]["destination_port"],
        "protocol": "SSH",
        "method": "",
        "path": "",
        "payload": event["payload"],
        "user_agent": "",
        "event_style": event["event_type"],
        "attack_type": "NORMAL",
        "severity": 0,
        "risk_score": 0,
        "confidence": 1.0,
        "target_service": TARGETS["ssh"]["name"],
    }


def generate_network_log():
    event = random.choice(NORMAL_NETWORK_EVENTS)
    source_ip = random.choice(NORMAL_SOURCE_IPS)

    return {
        "timestamp": random_timestamp(),
        "label": "NORMAL",
        "is_attack": 0,
        "sensor_type": "network",
        "source_ip": source_ip,
        "destination_ip": random.choice([
            "172.20.0.2",
            "172.20.0.3",
            "172.20.0.4",
            "172.20.0.5",
        ]),
        "destination_port": event["destination_port"],
        "protocol": event["protocol"],
        "method": "",
        "path": "",
        "payload": event["payload"],
        "user_agent": "",
        "event_style": event["event_type"],
        "attack_type": "NORMAL",
        "severity": 0,
        "risk_score": 0,
        "confidence": 1.0,
        "target_service": "company-network",
    }


def main():
    output_file = "ai_normal_training_logs.csv"

    rows = []

    for _ in range(250):
        rows.append(generate_web_log())

    for _ in range(100):
        rows.append(generate_ssh_log())

    for _ in range(150):
        rows.append(generate_network_log())

    random.shuffle(rows)

    fieldnames = [
        "timestamp",
        "label",
        "is_attack",
        "sensor_type",
        "source_ip",
        "destination_ip",
        "destination_port",
        "protocol",
        "method",
        "path",
        "payload",
        "user_agent",
        "event_style",
        "attack_type",
        "severity",
        "risk_score",
        "confidence",
        "target_service",
    ]

    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Created {output_file}")
    print(f"Rows: {len(rows)}")


if __name__ == "__main__":
    main()
