# Hack Reaper Backend + Database Server

Flask backend and PostgreSQL database server for the Hack Reaper intelligent honeypot and threat analysis system.

The backend receives classified/normalized events from the ingestion API, stores them in the database, exposes dashboard query/statistics endpoints, and streams new attacks to the frontend using Server-Sent Events (SSE).

## Main Features

- `POST /api/events` for one honeypot attack event
- `POST /api/events/bulk` for multiple attack events
- Flexible ingestion schema with common aliases from honeypot/ingestion systems
- PostgreSQL in Docker Compose, SQLite fallback for local development
- SQLAlchemy + Flask-Migrate/Alembic database migrations
- Indexed event table for time, IP, attack type, honeypot, and severity filters
- API key authentication for ingestion endpoints
- Optional HMAC request signing
- Basic request size limit and rate limiting
- Dashboard query endpoints with filtering, pagination, and sorting
- Statistics endpoints for charts: counts by type, honeypot, source IP, country, and trend buckets
- Live frontend dashboard served from `/`
- SSE live event feed at `/api/events/stream`

## Project Structure

```text
hack_reaper_backend/
├── app/
│   ├── models/
│   │   ├── attack_event.py
│   │   ├── attack_type.py
│   │   └── honeypot.py
│   ├── routes/
│   │   ├── events.py
│   │   ├── stats.py
│   │   └── stream.py
│   ├── services/
│   │   ├── auth.py
│   │   ├── normalization.py
│   │   └── realtime.py
│   ├── __init__.py
│   └── extensions.py
├── frontend/
│   └── index.html
├── migrations/
├── config.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── run.py
```

## Quick Start with Docker Compose

1. Create `.env` from the example:

```bash
cp .env.example .env
```

2. Start backend + PostgreSQL:

```bash
docker compose up --build
```

3. Open the dashboard:

```text
http://localhost:5000
```

4. Health check:

```bash
curl http://localhost:5000/api/health
```

## Local Development without Docker

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

For SQLite local testing, change `DATABASE_URL` in `.env` to:

```env
DATABASE_URL=sqlite:///instance/hackreaper.db
```

Then run:

```bash
export FLASK_APP=run.py  # Windows PowerShell: $env:FLASK_APP="run.py"
flask db upgrade
python run.py
```

## Ingestion Authentication

The ingestion endpoint requires this header when `REQUIRE_INGESTION_AUTH=true`:

```text
X-API-Key: dev-ingestion-key-change-me
```

The API key value is configured in `.env`:

```env
INGESTION_API_KEY=dev-ingestion-key-change-me
```

### Optional HMAC Signature

If `INGESTION_HMAC_SECRET` is set, the ingestion client must also send:

```text
X-Timestamp: <unix_seconds>
X-Signature: sha256=<hex_hmac>
```

HMAC message format:

```text
<timestamp>.<raw_request_body>
```

## Event Ingestion Contract

### Required logical field

Only the source IP is strictly required. Accepted aliases:

```text
source_ip, src_ip, attacker_ip, ip, remote_addr, remote_ip
```

Recommended fields:

```json
{
  "honeypot_id": "web-login-01",
  "service_type": "web-login",
  "source_ip": "185.220.101.10",
  "source_port": 50244,
  "destination_port": 8080,
  "attack_type": "SQLI",
  "method": "POST",
  "path": "/login",
  "query_string": "",
  "payload": "username=admin' OR '1'='1&password=x",
  "user_agent": "curl/8.0",
  "confidence": 0.93,
  "severity": 5,
  "country": "Netherlands",
  "city": "Amsterdam",
  "timestamp": "2026-01-10T12:20:00Z"
}
```

### Single event example

```bash
curl -X POST http://localhost:5000/api/events \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-ingestion-key-change-me" \
  -d '{
    "honeypot_id":"web-login-01",
    "service_type":"web-login",
    "source_ip":"192.0.2.44",
    "attack_type":"SQL Injection",
    "method":"POST",
    "path":"/login",
    "payload":"admin OR 1=1",
    "confidence":0.91,
    "severity":5
  }'
```

### Bulk event example

```bash
curl -X POST http://localhost:5000/api/events/bulk \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-ingestion-key-change-me" \
  -d '{"events":[
    {"honeypot_id":"hp-1","source_ip":"192.0.2.10","attack_type":"XSS","path":"/search","payload":"<script>alert(1)</script>","severity":4},
    {"honeypot_id":"hp-2","source_ip":"198.51.100.5","attack_type":"BRUTE_FORCE","path":"/login","severity":4}
  ]}'
```

## Dashboard Query API

### List events

```text
GET /api/events?page=1&per_page=25&last_hours=24
```

Supported filters:

```text
attack_type
source_ip
honeypot_key or honeypot_id
country
severity_min
search
start / from
end / to
last_hours
sort = created_at | received_at | severity | confidence | id
order = asc | desc
```

Example:

```bash
curl "http://localhost:5000/api/events?attack_type=SQLI&last_hours=24&per_page=10"
```

### Statistics summary

```text
GET /api/stats/summary?last_hours=24
```

Returns:

- total events
- high severity events
- unique source IPs
- active honeypots
- counts by attack type
- counts by honeypot
- top source IPs
- top countries
- latest events

### Trends

```text
GET /api/stats/trends?hours=24
```

Returns hourly buckets for charting.

### Live stream

```text
GET /api/events/stream
```

This is an SSE endpoint. The frontend dashboard uses it directly through `EventSource`.

## Database Tables

### `honeypots`

Stores honeypot/sensor metadata.

### `attack_types`

Stores normalized attack labels such as `SQLI`, `XSS`, `BRUTE_FORCE`, `PORT_SCAN`, and `UNKNOWN`.

### `attack_events`

Stores the actual security events. Main indexed fields:

- `created_at`
- `received_at`
- `source_ip`
- `attack_type`
- `honeypot_key`
- `country`
- `severity`

## Notes for Integration with the Ingestion API

The ingestion API can send either its internal field names or the aliases supported by `app/services/normalization.py`.

Minimum valid event:

```json
{
  "source_ip": "192.0.2.10"
}
```

Better event for dashboard and reporting:

```json
{
  "honeypot_id": "web-hp-01",
  "source_ip": "192.0.2.10",
  "attack_type": "XSS",
  "method": "GET",
  "path": "/search",
  "payload": "<script>alert(1)</script>",
  "confidence": 0.88,
  "severity": 4,
  "country": "Jordan"
}
```

## Important Demo Commands

Reset Docker database completely:

```bash
docker compose down -v
docker compose up --build
```

View backend logs:

```bash
docker compose logs -f backend
```

Run migrations manually:

```bash
flask db upgrade
```
