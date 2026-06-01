from flask import Flask, request, jsonify
import json, re, time, uuid
from collections import defaultdict
from datetime import datetime

app = Flask(__name__)

try:
    with open("attack_signatures.json") as f:
        SIG = json.load(f)
except Exception as e:
    print(f"[!] Warning: Could not load attack_signatures.json: {e}")
    SIG = {}

EVENTS = []
ALERTS = []
COUNTERS = defaultdict(list)

def match_patterns(text, patterns):
    matches = 0
    for p in patterns:
        if re.search(p, text):
            matches += 1
    return matches

def analyze(event):
    score = 0
    findings = []
    sensor = event.get("sensor_type", "unknown")
    text = json.dumps(event)

    if sensor in SIG:
        for attack_name, cfg in SIG[sensor].items():
            if "patterns" in cfg:
                num_matches = match_patterns(text, cfg["patterns"])
                if num_matches > 0:
                    weight = cfg.get("weight", 30)
                    score += (weight * num_matches)
                    findings.append({
                        "attack_type": attack_name,
                        "severity": cfg.get("severity", "Medium"),
                        "matches": num_matches,
                        "description": cfg.get("description", f"Detected {attack_name} patterns")
                    })

    ip = event.get("network", {}).get("source_ip", "unknown")
    now = time.time()
    COUNTERS[ip].append(now)
    COUNTERS[ip] = [t for t in COUNTERS[ip] if now - t < 60]
    if len(COUNTERS[ip]) > 10:
        score += 25
        findings.append({
            "attack_type": "rapid_activity",
            "severity": "Medium",
            "matches": len(COUNTERS[ip]),
            "description": "High frequency of requests detected (Potential Brute Force/DoS)"
        })

    if score >= 150: classification = "critical"
    elif score >= 100: classification = "high"
    elif score >= 60: classification = "medium"
    elif score >= 20: classification = "low"
    else: classification = "normal"

    return classification, score, findings

@app.route("/ingest", methods=["POST"])
def ingest():
    raw_event = request.get_json(force=True, silent=True)
    if not raw_event: 
        return jsonify({"error": "Invalid data"}), 400

    try:
        raw_event["received_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        EVENTS.append(raw_event)

        classification, score, findings = analyze(raw_event)

        # --- الحل الجذري: البحث عن الـ IP في كل الاحتمالات ---
        # 1. نبحث في network/source_ip
        # 2. نبحث في الـ root الخاص بالـ json المرسل (في حال سنسور الـ SSH بعته مباشرة)
        # 3. نبحث في أي مفتاح اسمه ip أو src_ip
        src_ip = (
            raw_event.get("network", {}).get("source_ip") or 
            raw_event.get("source_ip") or 
            raw_event.get("ip") or 
            raw_event.get("src_ip") or
            "unknown"
        )
        # ---------------------------------------------------
        # --- استخلاص البيانات الإضافية من الحدث الخام ---
        geo = raw_event.get("geo_location") or raw_event.get("network", {}).get("geo")
        ua = raw_event.get("user_agent") or raw_event.get("http", {}).get("user_agent")

        clean_payload = raw_event.get("payload", raw_event.get("http", raw_event.get("data", raw_event.get("body", {}))))

        output_alert = {
            "alert_id": str(uuid.uuid4())[:8],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "sensor_info": {
                "type": raw_event.get("sensor_type", "unknown"),
                "source_ip": src_ip,
                "geo_location": geo, # أضفناه هون
                "user_agent": ua     # أضفناه هون
            },
            "security_analysis": {
                "classification": classification,
                "risk_score": score,
                "threat_details": findings
            },
            "raw_payload": clean_payload # خليه زي ما هو، مهم جداً!
        }
        if classification != "normal":
            ALERTS.append(output_alert)

        # طباعة للتأكد في الـ Console
        print(f"[*] Analysis: {classification.upper()} | IP: {src_ip} | Sensor: {output_alert['sensor_info']['type']}")
        
        return jsonify(output_alert), 200

    except Exception as e:
        print(f"[!] Error in Ingest: {e}")
        return jsonify({"error": "Internal processing error"}), 500

@app.route("/events")
def get_events():
    return jsonify(EVENTS)

@app.route("/alerts")
def get_alerts():
    return jsonify(ALERTS)

if __name__== "__main__":
    app.run(host="0.0.0.0", port=5000)
