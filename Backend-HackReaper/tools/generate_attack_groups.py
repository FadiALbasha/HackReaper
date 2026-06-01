import random
from datetime import datetime, timedelta, timezone

import requests


BACKEND_URL = "http://localhost:5000/api/alerts/groups"
API_KEY = "dev-ingestion-key-change-me"


# Company / honeypot infrastructure:
# 172.20.0.2 = API server
# 172.20.0.3 = Web honeypot
# 172.20.0.4 = SSH honeypot
# 172.20.0.5 = Context aggregator
# 172.20.0.6 = ML inference server
#
# These are simulated compromised/internal attacker hosts.
SOURCE_IPS = [
    "172.20.0.50",
    "172.20.0.51",
    "172.20.0.52",
    "172.20.0.53",
    "172.20.0.54",
    "172.20.0.55",
    "172.20.0.56",
    "172.20.0.57",
    "172.20.0.58",
    "172.20.0.59",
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


WEB_ATTACKS = [
    {
        "category": "web",
        "attack_type": "SQL Injection",
        "event_style": "APP_LAYER_INJECTION_ALERT",
        "severity": "High",
        "risk_score": 120,
        "method": "POST",
        "path": "/login",
        "body": "admin' OR '1'='1 --",
        "user_agent": "sqlmap/1.7",
    },
    {
        "category": "web",
        "attack_type": "XSS",
        "event_style": "APP_LAYER_XSS_ALERT",
        "severity": "High",
        "risk_score": 95,
        "method": "GET",
        "path": "/search",
        "body": "<script>alert(document.cookie)</script>",
        "user_agent": "Mozilla/5.0",
    },
    {
        "category": "web",
        "attack_type": "Command Injection",
        "event_style": "APP_LAYER_COMMAND_INJECTION_ALERT",
        "severity": "Critical",
        "risk_score": 155,
        "method": "POST",
        "path": "/admin",
        "body": "test; whoami",
        "user_agent": "curl/8.0",
    },
    {
        "category": "web",
        "attack_type": "Path Traversal",
        "event_style": "APP_LAYER_PATH_TRAVERSAL_ALERT",
        "severity": "High",
        "risk_score": 130,
        "method": "GET",
        "path": "/../../etc/passwd",
        "body": "../../etc/passwd",
        "user_agent": "Mozilla/5.0",
    },
    {
        "category": "web",
        "attack_type": "File Upload Attack",
        "event_style": "APP_LAYER_FILE_UPLOAD_ALERT",
        "severity": "High",
        "risk_score": 105,
        "method": "POST",
        "path": "/upload",
        "body": "filename=shell.php&content=<?php system($_GET['cmd']); ?>",
        "user_agent": "curl/8.0",
    },
]


SSH_ATTACKS = [
    {
        "category": "ssh",
        "attack_type": "Brute Force",
        "event_style": "SSH_BRUTE_FORCE_ALERT",
        "severity": "High",
        "risk_score": 110,
        "command": "failed login root/root",
    },
    {
        "category": "ssh",
        "attack_type": "Brute Force",
        "event_style": "SSH_BRUTE_FORCE_ALERT",
        "severity": "High",
        "risk_score": 115,
        "command": "failed login admin/password",
    },
    {
        "category": "ssh",
        "attack_type": "Credential Stuffing",
        "event_style": "SSH_CREDENTIAL_STUFFING_ALERT",
        "severity": "High",
        "risk_score": 105,
        "command": "reused leaked credentials against ssh service",
    },
]


NETWORK_ATTACKS = [
    {
        "category": "network",
        "attack_type": "Port Scan",
        "event_style": "NETWORK_RECON_PROBE",
        "severity": "Medium",
        "risk_score": 70,
        "ports": "21,22,23,25,53,80,443,3306,8080",
    },
    {
        "category": "network",
        "attack_type": "Service Enumeration",
        "event_style": "NETWORK_SERVICE_ENUMERATION",
        "severity": "Medium",
        "risk_score": 65,
        "service": "HTTP and SSH banner grabbing",
    },
    {
        "category": "network",
        "attack_type": "Internal Reconnaissance",
        "event_style": "INTERNAL_NETWORK_RECON",
        "severity": "High",
        "risk_score": 100,
        "service": "sweep across internal subnet",
    },
]


def classification_from_max_score(score):
    if score >= 150:
        return "CRITICAL"
    if score >= 100:
        return "HIGH"
    if score >= 60:
        return "MEDIUM"
    if score >= 20:
        return "LOW"
    return "NORMAL"


def random_base_time_over_last_week():
    """
    Generate timestamps distributed across the last 7 days,
    with random hours/minutes/seconds.
    """
    now = datetime.now(timezone.utc)
    return now - timedelta(
        days=random.randint(0, 6),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59),
    )


def make_event(source_ip, attack, timestamp):
    category = attack["category"]

    if category == "web":
        return {
            "event_style": attack["event_style"],
            "timestamp": timestamp,
            "sensor_type": "web",
            "honeypot_id": TARGETS["web"]["name"],
            "attack_type": attack["attack_type"],
            "severity": attack["severity"],
            "risk_score": attack["risk_score"],
            "confidence": round(random.uniform(0.82, 0.99), 2),
            "source_ip": source_ip,
            "destination_ip": TARGETS["web"]["destination_ip"],
            "destination_port": TARGETS["web"]["destination_port"],
            "raw_payload": {
                "method": attack["method"],
                "path": attack["path"],
                "body": attack["body"],
                "user_agent": attack["user_agent"],
                "source_ip": source_ip,
                "destination_ip": TARGETS["web"]["destination_ip"],
                "destination_port": TARGETS["web"]["destination_port"],
                "target_service": TARGETS["web"]["name"],
            },
        }

    if category == "ssh":
        return {
            "event_style": attack["event_style"],
            "timestamp": timestamp,
            "sensor_type": "ssh",
            "honeypot_id": TARGETS["ssh"]["name"],
            "attack_type": attack["attack_type"],
            "severity": attack["severity"],
            "risk_score": attack["risk_score"],
            "confidence": round(random.uniform(0.80, 0.98), 2),
            "source_ip": source_ip,
            "destination_ip": TARGETS["ssh"]["destination_ip"],
            "destination_port": TARGETS["ssh"]["destination_port"],
            "raw_payload": {
                "command": attack["command"],
                "source_ip": source_ip,
                "destination_ip": TARGETS["ssh"]["destination_ip"],
                "destination_port": TARGETS["ssh"]["destination_port"],
                "target_service": TARGETS["ssh"]["name"],
            },
        }

    return {
        "event_style": attack["event_style"],
        "timestamp": timestamp,
        "sensor_type": "network",
        "honeypot_id": TARGETS["network"]["name"],
        "attack_type": attack["attack_type"],
        "severity": attack["severity"],
        "risk_score": attack["risk_score"],
        "confidence": round(random.uniform(0.70, 0.92), 2),
        "source_ip": source_ip,
        "destination_ip": TARGETS["network"]["destination_ip"],
        "destination_port": TARGETS["network"]["destination_port"],
        "raw_payload": {
            "target": TARGETS["network"]["destination_ip"],
            "ports": attack.get("ports"),
            "service": attack.get("service"),
            "description": "Internal company network reconnaissance",
            "source_ip": source_ip,
            "destination_ip": TARGETS["network"]["destination_ip"],
            "target_service": TARGETS["network"]["name"],
        },
    }


def make_group(index):
    source_ip = random.choice(SOURCE_IPS)
    num_events = random.randint(2, 6)

    attack_pool = WEB_ATTACKS + SSH_ATTACKS + NETWORK_ATTACKS
    selected_attacks = random.choices(attack_pool, k=num_events)

    base_time = random_base_time_over_last_week()

    events = []
    max_score = 0

    for i, attack in enumerate(selected_attacks):
        timestamp = (
            base_time + timedelta(minutes=random.randint(1, 180) * i)
        ).isoformat().replace("+00:00", "Z")

        event = make_event(source_ip, attack, timestamp)
        max_score = max(max_score, event["risk_score"])
        events.append(event)

    first_day = base_time.strftime("%Y%m%d")
    return {
        "group_id": f"week-test-{first_day}-{index:04d}-{source_ip.replace('.', '-')}",
        "source_ip": source_ip,
        "geo_location": "Company Internal Network",
        "classification": classification_from_max_score(max_score),
        "total_events": len(events),
        "events": events,
    }


def post_batch(groups, batch_number):
    response = requests.post(
        BACKEND_URL,
        json=groups,
        headers={
            "Content-Type": "application/json",
            "X-API-Key": API_KEY,
        },
        timeout=60,
    )

    print(f"Batch {batch_number}: Status {response.status_code}")

    if response.status_code not in (200, 201):
        print(response.text[:1000])
    else:
        try:
            body = response.json()
            print(
                f"  stored_groups={body.get('stored_groups')} "
                f"stored_events={body.get('stored_events')}"
            )
        except Exception:
            print(response.text[:1000])


def main():
    # 80 groups, each with 2-6 events, distributed over the last week.
    groups = [make_group(i) for i in range(1, 81)]

    batch_size = 10

    for batch_number, start in enumerate(range(0, len(groups), batch_size), 1):
        batch = groups[start:start + batch_size]
        post_batch(batch, batch_number)




if __name__ == "__main__":
    main()
