from flask import Flask, jsonify

import requests

from collections import defaultdict

import json

import uuid
API_URL = "http://172.20.0.2:5000/alerts"  # رابط API الأصلي

app = Flask(__name__)

# تصنيف risk score إلى مستوى نهائي

def classify_risk(score):

    if score >= 150:

        return "critical"

    elif score >= 100:

        return "high"

    elif score >= 60:

        return "medium"

    elif score >= 20:

        return "low"

    else:

        return "normal"

# جلب كل alerts من API الأصلي

def fetch_alerts():

    try:

        resp = requests.get(API_URL, timeout=2)

        if resp.status_code == 200:

            return resp.json()

    except:

        pass

    return []

# تنسيق raw_payload للويب ليظهر عمودي

def format_payload(payload, sensor_type):

    if sensor_type == "web" and isinstance(payload, dict):

        return {k: v for k, v in payload.items()}

    return payload

# دالة لطباعة الـ output منسق في console

def pretty_print(result):

    for alert in result:

        print("="*50)

        print(f"IP: {alert['source_ip']}")

        print(f"Classification: {alert['classification'].upper()}")

        print(f"Total Events: {alert['total_events']}")

        for i, e in enumerate(alert['events'], 1):

            print("-"*50)

            print(f"[{i}] Timestamp: {e['timestamp']}")

            print(f"    Sensor: {e['sensor_type']}")

            print(f"    Attack Type: {e['attack_type']}")

            print(f"    Severity: {e['severity']}")

            print(f"    Risk Score: {e['risk_score']}")

            print("    Payload:")

            payload = e['raw_payload']

            if isinstance(payload, dict):

                for k, v in payload.items():

                    print(f"        {k}: {v}")

            else:

                print(f"        {payload}")

        print("="*50+"\n")
@app.route("/alerts")
def aggregated_alerts():
    # 1. جلب البيانات من المصدرين
    BASE_URL = "http://172.20.0.2:5000"
    try:
        alerts_resp = requests.get(f"{BASE_URL}/alerts", timeout=2).json()
    except: alerts_resp = []
    try:
        events_resp = requests.get(f"{BASE_URL}/events", timeout=2).json()
    except: events_resp = []

    # 2. قائمة العناوين الموثوقة (مختبرك) لاستثنائها تماماً
    my_lab_ips = ["172.20.0.5", "172.20.0.4", "172.20.0.3", "172.20.0.2", "127.0.0.1"]

    aggregated = defaultdict(list)

    # 3. معالجة الـ Alerts (الويب و SSH)
    for a in alerts_resp:
        src = a.get("sensor_info", {}).get("source_ip")
        if src not in my_lab_ips:
            aggregated[src].append(a)

    # 4. معالجة الـ Events (النتورك)
    for e in events_resp:
        if e.get("sensor_type") == "network":
            src = e.get("source_ip") or e.get("network", {}).get("source_ip")
            if src not in my_lab_ips:
                aggregated[src].append(e)

    result = []
    for ip, alerts in aggregated.items():
        # ترتيب الأحداث حسب الوقت
        alerts_sorted = sorted(alerts, key=lambda x: x.get("timestamp", x.get("received_at", "")))
        
        # استخراج الـ Geo-Location للمجموعة لعرضه فوق في الـ Root
        group_geo = "Unknown"
        for a in alerts_sorted:
            found_geo = a.get("sensor_info", {}).get("geo_location")
            if found_geo:
                group_geo = found_geo
                break

        # تحديد التصنيف العام للمجموعة بناءً على أعلى سكور
        max_score = max((a.get("security_analysis", {}).get("risk_score", 0) for a in alerts_sorted if "security_analysis" in a), default=0)
        final_class = classify_risk(max_score)

        formatted_events = []
        for a in alerts_sorted:
            s_type = a.get("sensor_info", {}).get("type") or a.get("sensor_type")

            # --- حالة النتورك (تنظيف الزحمة والتكرار) ---
            if s_type == "network" or ("event_type" in a and "sensor_info" not in a):
                raw_data = a.copy()
                keys_to_remove = ["timestamp", "received_at", "source_ip", "event_type", "payload", "sensor_type", "destination_ip", "destination_port"]
                for key in keys_to_remove:
                    raw_data.pop(key, None)

                event_entry = {
                    "event_style": "NETWORK_RECON_PROBE",
                    "critical_info": {
                        "timestamp": a.get("received_at") or a.get("timestamp"),
                        "source_ip": a.get("source_ip") or ip,
                        "event_type": a.get("event_type"),
                        "target": f"{a.get('destination_ip')}:{a.get('destination_port')}"
                    },
                    "threat_summary": a.get("payload"),
                    "additional_technical_details": raw_data
                }
            
            # --- حالة الويب و SSH ---
            else:
                style_name = "TERMINAL_INTERACTIVE_SESSION" if s_type == "ssh" else "APP_LAYER_INJECTION_ALERT"
                
                event_entry = {
                    "event_style": style_name,
                    "timestamp": a.get("timestamp"),
                    "sensor_type": s_type,
                    "attack_type": a.get("security_analysis", {}).get("threat_details", [{}])[0].get("attack_type", "Exploit"),
                    "severity": a.get("security_analysis", {}).get("threat_details", [{}])[0].get("severity", "High"),
                    "risk_score": a.get("security_analysis", {}).get("risk_score", 0),
                    "raw_payload": a.get("raw_payload", {})
                }

                # إضافة الـ user_agent فقط إذا كان النوع ويب
                if s_type == "web":
                    event_entry["user_agent"] = a.get("sensor_info", {}).get("user_agent", "N/A")

            formatted_events.append(event_entry)

        # النتيجة النهائية للمجموعة
        result.append({
            "group_id": str(uuid.uuid4())[:8],
            "source_ip": ip,
            "geo_location": group_geo, # يظهر في الأعلى بجانب الـ IP
            "classification": final_class.upper(),
            "total_events": len(alerts_sorted),
            "events": formatted_events
        })

    return app.response_class(
        response=json.dumps(result, indent=4),
        status=200,
        mimetype='application/json'
    )
#@app.route("/alerts")

#def aggregated_alerts():

 #   events = fetch_alerts()

  #  aggregated = defaultdict(list)

    # جمع كل الأحداث حسب IP

   # for e in events:

    #    ip = (

   # e.get("sensor_info", {}).get("source_ip")

   # or e.get("network", {}).get("source_ip")

   # or "unknown"

#)
 #       aggregated[ip].append(e)

  #  result = []

    # إنشاء alert واحد لكل IP
   # for ip, alerts in aggregated.items():

    #    alerts_sorted = sorted(alerts, key=lambda x: x.get("timestamp", ""))

     #   max_score = max(a.get("security_analysis", {}).get("risk_score", 0) for a in alerts_sorted)

      #  final_class = classify_risk(max_score)

       # formatted_events = []

       # for a in alerts_sorted:

        #    sensor_type = a.get("sensor_info", {}).get("type", "unknown")

         #   formatted_events.append({

          #      "timestamp": a.get("timestamp"),

           #     "sensor_type": sensor_type,

            #    "attack_type": a.get("security_analysis", {}).get("threat_details", [{}])[0].get("attack_type", "unknown"),

             #   "severity": a.get("security_analysis", {}).get("threat_details", [{}])[0].get("severity", "unknown"),

              #  "risk_score": a.get("security_analysis", {}).get("risk_score", 0),

               # "raw_payload": format_payload(a.get("raw_payload", {}), sensor_type)

           # })

       # combined_alert = {
        #    "group_id": str(uuid.uuid4())[:8], # توليد ID خاص بالمجموعة (الـ IP الواحد) 

         #   "source_ip": ip,

          #  "classification": final_class,

           # "total_events": len(alerts_sorted),

          #  "events": formatted_events

       # }

       # result.append(combined_alert)

    # عرض منسق في console

    #pretty_print(result)

    # إرجاع JSON منسق للويب

    #return app.response_class(

     #   response=json.dumps(result, indent=4),

      #  status=200,

       # mimetype='application/json'

    #)
# --- إضافة صفحة خاصة لأحداث النتورك فقط ---
@app.route("/network-raw")
def network_raw_page():
    RAW_URL = "http://172.20.0.2:5000/events" 
    
    # 1. قائمة كل عناوين الأجهزة الموثوقة في مختبرك
    my_lab_ips = [
        "172.20.0.5",  # Aggregation
        "172.20.0.4",  # SSH Honeypot
        "172.20.0.3",  # Web Honeypot
        "172.20.0.2",  # API Server
        "127.0.0.1"    # Localhost
    ]

    try:
        resp = requests.get(RAW_URL, timeout=2)
        all_events = resp.json() if resp.status_code == 200 else []
    except:
        all_events = []

    # 2. الفلترة الذكية (استثناء أي تواصل داخلي - ذهاباً وإياباً)
    network_events = []
    for e in all_events:
        # جلب المصدر والوجهة من بيانات الحدث
        src = e.get("source_ip") or e.get("network", {}).get("source_ip")
        dst = e.get("destination_ip") or e.get("network", {}).get("destination_ip")
        
        # الشرط: 
        # - يجب أن يكون نوع الحدث network
        # - يجب ألا يكون المصدر (src) ضمن أجهزتنا
        # - ويجب ألا تكون الوجهة (dst) ضمن أجهزتنا (اختياري حسب رغبتك)
        # هنا سنركز على أن "المصدر" ليس منا لضمان استبعاد أي فعل صادر من مختبرنا
        if e.get("sensor_type") == "network" and src not in my_lab_ips:
            network_events.append(e)

    # 3. عرض البيانات المصفاة (نفس التنسيق الاحترافي السابق)
    final_output = []
    for e in network_events:
        raw_data = e.copy()
        keys_to_remove = ["timestamp", "received_at", "source_ip", "event_type", "payload", "sensor_type"]
        for key in keys_to_remove:
            raw_data.pop(key, None)

        final_output.append({
            "critical_info": {
                "timestamp": e.get("received_at") or e.get("timestamp"),
                "source_ip": e.get("source_ip"),
                "event_type": e.get("event_type")
            },
            "threat_summary": e.get("payload"),
            "additional_technical_details": raw_data
        })

    return app.response_class(
        response=json.dumps(final_output, indent=4),
        status=200,
        mimetype='application/json'
    )
if __name__== "__main__":

    app.run(host="0.0.0.0", port=7000)

