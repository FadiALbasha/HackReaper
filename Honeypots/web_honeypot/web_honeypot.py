from __future__ import annotations

from flask import Flask, render_template, request, redirect, session, url_for, abort

from functools import wraps

import requests

import random

import time

import geoip2.database

# 2. افتح قاعدة البيانات مرة واحدة عند بداية السيرفر

reader = geoip2.database.Reader('/app/GeoLite2-City.mmdb')

app = Flask(__name__)

app.secret_key = "change-this-secret"

API_URL = "http://172.20.0.2:5000/ingest"

# =========================

# FAKE SITE DATA

# =========================

FAKE_SYSTEM = {

    "users": [

        {"id": 1, "username": "admin", "password": "admin", "role": "admin", "email": "admin@wp.local"},

        {"id": 2, "username": "dev", "password": "dev", "role": "editor", "email": "dev@wp.local"},

        {"id": 3, "username": "john", "password": "john", "role": "user", "email": "john@wp.local"},

    ],

    "posts": [

        {

            "id": 1,

            "title": "Welcome to WordPress",

            "content": "This is the first post in the system. Use the dashboard tools to manage content and media.",

            "author": "admin",

            "image": "/static/img/1.jpg",

        },

        {

            "id": 2,

            "title": "Security Tips",

            "content": "Keep your plugins up to date and review logs regularly to detect suspicious activity.",

            "author": "dev",

            "image": "/static/img/2.jpg",

        },

        {

            "id": 3,

            "title": "Media Optimization Guide",

            "content": "Compress images before uploading them to improve page load performance.",

            "author": "john",

            "image": "/static/img/3.jpg",

        },

    ],

    "plugins": [

        {"name": "SEO Optimizer", "status": "Active", "version": "4.1.2"},

        {"name": "Cache Engine", "status": "Active", "version": "2.9.0"},

        {"name": "Security Scanner", "status": "Disabled", "version": "1.4.7"},

    ],

    "config": {

        "db_user": "root",

        "db_pass": "SuperSecret123",

        "db_name": "wordpress",

        "db_host": "internal-db.local",

    },

    "stats": {

        "users": 12,

        "posts": 45,

        "sessions": 3,

        "alerts": 2,

    }

}

FAKE_FILES = {

    "config.php": """<?php

define('DB_NAME', 'wordpress');

define('DB_USER', 'root');

define('DB_PASSWORD', 'SuperSecret123');

define('DB_HOST', 'internal-db.local');

define('DEBUG_LOG', '/var/www/html/debug.log');

define('LEGACY_INCLUDE', '/var/www/html/includes/legacy.php');

?>""",

    "debug.log": """[INFO] backup started

[WARN] backup failed at /var/backups/site-backup.sql

[WARN] include error in /var/www/html/includes/legacy.php

[INFO] attempted read of /etc/passwd blocked

[INFO] internal hosts file synced from /etc/hosts

""",

    "notes.txt": """TODO:

- remove legacy include paths

- review debug mode

- check backup permissions

- move internal_hosts.txt out of web root

""",

    "/etc/passwd": """root:x:0:0:root:/root:/bin/bash

daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin

www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin

mysql:x:27:27:MySQL Server:/var/lib/mysql:/bin/false

""",

    "/etc/hosts": """127.0.0.1 localhost

10.0.0.5 internal-db.local

10.0.0.8 backup.local

10.0.0.12 old-admin.local

""",

    "/var/backups/site-backup.sql": """-- WordPress backup

INSERT INTO users VALUES (1,'admin','admin@wp.local','$P$hash');

INSERT INTO users VALUES (2,'dev','dev@wp.local','$P$hash');

INSERT INTO users VALUES (3,'john','john@wp.local','$P$hash');

""",

    "internal_hosts.txt": """internal-db.local

backup.local

old-admin.local

"""

}

VISIBLE_FILES = [

    "config.php",

    "debug.log",

    "notes.txt",

    "/var/backups/site-backup.sql",

    "internal_hosts.txt",

]

FAKE_DB = {

    "users": [

        {"id": 1, "username": "admin", "email": "admin@wp.local", "role": "administrator", "last_login": "2026-04-22 09:14:11"},

        {"id": 2, "username": "dev", "email": "dev@wp.local", "role": "editor", "last_login": "2026-04-22 11:02:03"},

        {"id": 3, "username": "john", "email": "john@wp.local", "role": "author", "last_login": "2026-04-21 18:45:20"},

    ],

    "posts": [
        {"id": 1, "title": "Welcome to WordPress", "author": "admin", "status": "published"},

        {"id": 2, "title": "Security Tips", "author": "dev", "status": "draft"},

        {"id": 3, "title": "Media Optimization Guide", "author": "john", "status": "published"},

    ],

    "options": [

        {"option_name": "siteurl", "option_value": "http://wp.local"},

        {"option_name": "admin_email", "option_value": "admin@wp.local"},

        {"option_name": "active_plugins", "option_value": "seo,cache,scanner"},

        {"option_name": "debug_mode", "option_value": "enabled"},

    ],

    "plugins": [

        {"name": "SEO Optimizer", "version": "4.1.2", "status": "active"},

        {"name": "Cache Engine", "version": "2.9.0", "status": "active"},

        {"name": "Security Scanner", "version": "1.4.7", "status": "disabled"},

    ],

    "tokens": [

        {"user": "admin", "token": "adm_9x2_kj11_fake", "scope": "full_access"},

        {"user": "dev", "token": "dev_1b8_aq22_fake", "scope": "editor_api"},

    ],

    "payments": [

        {"user_id": 1, "card_last4": "4242", "status": "active"},

        {"user_id": 2, "card_last4": "1881", "status": "expired"},

    ],

    "logs": [

        {"id": 1, "action": "login_success", "actor": "admin", "ip": "10.0.0.2"},

        {"id": 2, "action": "plugin_install", "actor": "dev", "ip": "10.0.0.3"},

        {"id": 3, "action": "backup_export", "actor": "admin", "ip": "10.0.0.5"},

    ],

    "backups": [

        {"id": 1, "name": "site-backup.sql", "path": "/var/backups/site-backup.sql", "size": "18MB"},

        {"id": 2, "name": "users-export.csv", "path": "/var/backups/users-export.csv", "size": "220KB"},

    ]

}
# =========================

# LIVE ACTIVITY

# =========================

LIVE_LOGS: list[dict[str, str]] = []

ACTIVITY_SEED = [

    "admin logged in",

    "dev updated post",

    "backup.sql accessed",

    "plugin installed",

    "media library refreshed",

    "new comment posted",

]

def log_event(msg: str) -> None:

    LIVE_LOGS.append({

        "time": time.strftime("%H:%M:%S"),

        "event": msg

    })

    if len(LIVE_LOGS) > 50:

        LIVE_LOGS.pop(0)

def generate_activity() -> None:

    if random.random() > 0.5:

        log_event(random.choice(ACTIVITY_SEED))

# =========================

# API

# =========================

def send_event(ip: str, payload, path: str, method: str = "POST") -> None:

    #try:

     #   response = reader.city(ip)

      #  geo = {

       #     "country": response.country.name,

        #    "city": response.city.name

       # }

   # except:

       # geo = {"country": "Unknown", "city": "Unknown"}

    event = {

        "sensor_type": "web",

        "network": {"source_ip": ip},

        "http": {

            "method": method,

            "path": path,

            "body": payload

        },

        "user_agent": request.headers.get("User-Agent", "unknown"),

        "geo_location":"Jordan"

    }

    try:

        requests.post(API_URL, json=event, timeout=1)

    except Exception:

        pass
# =========================

# STATE / PROFILE

# =========================

profiles: dict[str, dict] = {}

def get_profile(ip: str) -> dict:

    if ip not in profiles:

        profiles[ip] = {

            "stage": 0,

            "path": None,

            "flags": {

                "got_users": False,

                "got_cookie": False,

                "used_stolen_session": False,

                "got_config": False,

                "db_access": False,

                "got_cmd": False,

                "got_shell": False,

                "got_lfi": False,

                "got_hosts": False,

                "got_backup": False,

            },

            "stolen_session": "abc123xyz"

        }

    return profiles[ip]

def current_profile() -> dict:

    return get_profile(request.remote_addr)

# =========================

# AUTH / ACCESS GUARDS

# =========================

def require_login(fn):

    @wraps(fn)

    def wrapper(*args, **kwargs):

        if not session.get("logged"):

            return redirect(url_for("login"))

        return fn(*args, **kwargs)

    return wrapper

def require_stage(min_stage: int):

    def decorator(fn):

        @wraps(fn)

        def wrapper(*args, **kwargs):

            if current_profile()["stage"] < min_stage:

                abort(403)

            return fn(*args, **kwargs)

        return wrapper

    return decorator

# =========================

# DYNAMIC MENU

# =========================

def visible_menu() -> list[dict[str, str]]:

    if not session.get("logged"):

        return []

    p = current_profile()

    menu = [

        {"name": "Dashboard", "url": "/dashboard"},

        {"name": "Posts", "url": "/posts"},

        {"name": "Gallery", "url": "/gallery"},

    ]

    if p["stage"] >= 1:

        menu.extend([

            {"name": "Comments", "url": "/comments"},

            {"name": "Search", "url": "/search"},

            {"name": "Settings", "url": "/settings"},

            {"name": "File Manager", "url": "/files"},

            {"name": "Session Login", "url": "/session-login"},

        ])

    if p["flags"]["got_config"]:

        menu.append({"name": "Database Login", "url": "/db-login"})

    if p["stage"] >= 5:

        menu.append({"name": "Plugins", "url": "/upload"})

    return menu

@app.context_processor

def inject_menu():

    return {"menu_items": visible_menu()}

# =========================

# DETECTION

# =========================

def detect(payload: str) -> str | None:

    text = payload.lower()

    if "or 1=1" in text or "union" in text:

        return "SQL"

    if "<script" in text or "document.cookie" in text or "onerror=" in text:

        return "XSS"

    if ".php" in text:

        return "UPLOAD"

    if "../" in text or "/etc/passwd" in text or "/etc/hosts" in text or "config.php" in text:

        return "LFI"

    if ";" in text or "whoami" in text or "id" in text:

        return "CMD"

    return None
# =========================

# HTML HELPERS

# =========================

def render_table(rows):

    if not rows:

        return """

        <div class="card">

          <h3>Query Result</h3>

          <pre>Empty set</pre>

        </div>

        """

    headers = list(rows[0].keys())

    th = "".join([f"<th>{h}</th>" for h in headers])

    trs = ""

    for row in rows:

        tds = "".join([f"<td>{row[h]}</td>" for h in headers])

        trs += f"<tr>{tds}</tr>"

    return f"""

    <div class="card">

      <h3>Query Result</h3>

      <table>

        <tr>{th}</tr>

        {trs}

      </table>

    </div>

    """

def fake_db_console(query: str, profile: dict) -> str:

    q = query.lower().strip()

    if not profile["flags"].get("db_access"):

        return """

        <div class="card">

          <h3>Database Console</h3>

          <pre>Access denied: valid database credentials required</pre>

        </div>

        """

    if q in ["show tables", "tables", "list tables"]:

        rows = [

            {"table_name": "users"},

            {"table_name": "posts"},

            {"table_name": "options"},

            {"table_name": "plugins"},

            {"table_name": "tokens"},

            {"table_name": "payments"},

            {"table_name": "logs"},

            {"table_name": "backups"},

        ]

        return render_table(rows)

    if "users" in q:

        return render_table(FAKE_DB["users"])

    if "posts" in q:

        return render_table(FAKE_DB["posts"])

    if "options" in q or "wp_options" in q:

        return render_table(FAKE_DB["options"])

    if "plugins" in q:

        return render_table(FAKE_DB["plugins"])

    if "tokens" in q or "api_keys" in q or "sessions" in q:

        return render_table(FAKE_DB["tokens"])

    if "payments" in q or "billing" in q:

        return render_table(FAKE_DB["payments"])

    if "logs" in q or "audit" in q:

        return render_table(FAKE_DB["logs"])

    if "backup" in q or "backups" in q:

        return render_table(FAKE_DB["backups"])

    if "select" in q and "from" in q:

        return """

        <div class="card">

          <h3>Database Connection</h3>

          <pre>

Connected to: wordpress

User: root

Host: internal-db.local

Privileges: ALL

          </pre>

        </div>

        <div class="card">

          <pre>Query OK, 3 rows returned</pre>

        </div>

        """

    return """

    <div class="card">

      <h3>SQL Error</h3>

      <pre>You have an error in your SQL syntax near the supplied statement</pre>

    </div>

    """

# =========================

# CORE ENGINE

# =========================
def engine(ip: str, payload: str):

    profile = get_profile(ip)

    text = payload.lower()

    attack = detect(text)

    if not attack:

        return None

    log_event(f"[ATTACK] {ip} → {attack}")

    # Stage 0: must begin with SQL

    if profile["stage"] == 0:

        if attack == "SQL":

            profile["stage"] = 1

            profile["flags"]["got_users"] = True

            session["logged"] = True

            session["role"] = "admin"

            return """

            <div class="card">

              <h3>Query Results</h3>

              <table>

                <tr><th>User</th><th>Password Hash</th></tr>

                <tr><td>admin</td><td>$P$hash_admin</td></tr>

                <tr><td>dev</td><td>$P$hash_dev</td></tr>

              </table>

              <p class="hint">Choose your path: comments, settings, or file access.</p>

            </div>

            """

        return None

    # Stage 1: choose branch

    if profile["stage"] == 1:

        if attack == "XSS":

            profile["stage"] = 2

            profile["path"] = "XSS"

            profile["flags"]["got_cookie"] = True

            return f"""

            <div class="card">

              <h3>Comment Preview</h3>

              <pre>PHPSESSID={profile["stolen_session"]}</pre>

              <p class="hint">Use the stolen session in Session Login first.</p>

            </div>

            """

        if attack == "CMD":

            profile["stage"] = 5

            profile["path"] = "CMD"

            profile["flags"]["got_cmd"] = True

            return """

            <div class="card">

              <h3>System Output</h3>

              <pre>

uid=33(www-data)

$ ls

config.php

uploads/

debug.log

              </pre>

              <p class="hint">Plugin upload is now available.</p>

            </div>

            """

        if attack == "LFI":

            profile["stage"] = 2

            profile["path"] = "LFI"

            profile["flags"]["got_lfi"] = True

            return """

            <div class="card">

              <h3>File Read</h3>

              <pre>root:x:0:0:root:/root:/bin/bash</pre>

              <p class="hint">A config file exists.</p>

            </div>

            """

        return None

    # XSS branch

    if profile["path"] == "XSS":

        if profile["stage"] == 2:

            if "dashboard" in text:

                if profile["flags"]["used_stolen_session"]:

                    profile["stage"] = 3

                    return """

                    <div class="card">

                      <h3>Admin Session</h3>

                      <pre>Dashboard session valid</pre>

                      <p class="hint">Search for config data.</p>

                    </div>

                    """

                return """

                <div class="card">

                  <h3>Access Denied</h3>

                  <pre>Valid session cookie required</pre>

                </div>

                """

            return None

        if profile["stage"] == 3:

            if attack == "SQL" or "config" in text or "select" in text:

                profile["stage"] = 4

                profile["flags"]["got_config"] = True

                return f"""

                <div class="card">

                  <h3>Config Extract</h3>

                  <pre>

DB_HOST={FAKE_SYSTEM["config"]["db_host"]}

DB_NAME={FAKE_SYSTEM["config"]["db_name"]}

DB_USER={FAKE_SYSTEM["config"]["db_user"]}

DB_PASS={FAKE_SYSTEM["config"]["db_pass"]}

                  </pre>

                  <p class="hint">Database login panel is available.</p>

                </div>

                """

            return """

            <div class="card">

              <h3>Admin Data Exposure</h3>

              <pre>Users, Emails, Tokens visible</pre>

            </div>

            """

        if profile["stage"] == 4:

            if attack == "CMD":

                profile["stage"] = 5

                return """

                <div class="card">
              <h3>Command Execution</h3>

                  <pre>uid=33(www-data)</pre>

                  <p class="hint">Upload a plugin file.</p>

                </div>

                """

            return None

        if profile["stage"] == 5:

            if attack == "UPLOAD":

                profile["stage"] = 6

                profile["flags"]["got_shell"] = True

                return """

                <div class="card">

                  <h3>Upload Result</h3>

                  <pre>File uploaded: /uploads/shell.php</pre>

                </div>

                """

            return None

        if profile["stage"] >= 6:

            if "shell" in text:

                profile["stage"] = 7

                return """

                <div class="card">

                  <h3>Shell Output</h3>

                  <pre>

$ whoami

www-data

$ sudo -l

(ALL) NOPASSWD: ALL

Root Access Granted

                  </pre>

                </div>

                """

            return """

            <div class="card">

              <h3>Shell Ready</h3>

              <pre>/uploads/shell.php</pre>

            </div>

            """

    # CMD branch

    if profile["path"] == "CMD":

        if profile["stage"] == 5:

            if attack == "UPLOAD":

                profile["stage"] = 6

                profile["flags"]["got_shell"] = True

                return """

                <div class="card">

                  <h3>Upload Result</h3>

                  <pre>

Upload complete

Path: /uploads/shell.php

Status: Active

Size: 18 KB

                  </pre>

                </div>

                """

            return """

            <div class="card">

              <h3>Command Channel</h3>

              <pre>

uid=33(www-data)

$ ls

config.php

uploads/

debug.log

              </pre>

              <p class="hint">Upload a PHP plugin file.</p>

            </div>

            """

        if profile["stage"] >= 6:

            if "shell" in text:

                profile["stage"] = 7

                return """

                <div class="card">

                  <h3>Shell Output</h3>

                  <pre>

$ whoami

www-data

$ pwd

/var/www/html

$ sudo -l

(ALL) NOPASSWD: ALL

Root Access Granted

                  </pre>

                </div>

                """

            return """

            <div class="card">

              <h3>Shell Ready</h3>

              <pre>/uploads/shell.php</pre>

            </div>

            """

    # LFI branch

    if profile["path"] == "LFI":

        if profile["stage"] == 2:

            if "config" in text:

                profile["stage"] = 3

                profile["flags"]["got_config"] = True

                return f"""

                <div class="card">

                  <h3>Config Leak</h3>

                  <pre>

DB_HOST={FAKE_SYSTEM["config"]["db_host"]}

DB_NAME={FAKE_SYSTEM["config"]["db_name"]}

DB_USER={FAKE_SYSTEM["config"]["db_user"]}

DB_PASS={FAKE_SYSTEM["config"]["db_pass"]}

                  </pre>

                  <p class="hint">Inspect logs or hosts next. Database login panel is available.</p>

                </div>

                """

            return """

            <div class="card">

              <h3>File Read</h3>

              <pre>root:x:0:0:root:/root:/bin/bash</pre>

            </div>

            """

        if profile["stage"] == 3:

            if "/etc/hosts" in text:

                profile["flags"]["got_hosts"] = True

                return f"""

                <div class="card">

                  <h3>Hosts File</h3>

                  <pre>{FAKE_FILES["/etc/hosts"]}</pre>

                </div>

                """

            if "backup" in text:

                profile["flags"]["got_backup"] = True

                return f"""

                <div class="card">

                  <h3>Backup Dump</h3>

                  <pre>{FAKE_FILES["/var/backups/site-backup.sql"]}</pre>

                </div>

                """ 
            if attack == "CMD":

                profile["stage"] = 5

                return """

                <div class="card">

                  <h3>Command Execution</h3>

                  <pre>uid=33(www-data)</pre>

                  <p class="hint">Upload is now available.</p>

                </div>

                """

            return """

            <div class="card">

              <h3>Data Breach</h3>

              <pre>Config, hosts, and backup paths exposed</pre>

            </div>

            """

        if profile["stage"] == 5 and attack == "UPLOAD":

            profile["stage"] = 6

            return """

            <div class="card">

              <h3>Upload Result</h3>

              <pre>File uploaded: /uploads/shell.php</pre>

            </div>

            """

        if profile["stage"] >= 6 and "shell" in text:

            profile["stage"] = 7

            return """

            <div class="card">

              <h3>Shell Output</h3>

              <pre>Root Access Granted</pre>

            </div>

            """

    return None
# =========================

# HELPERS

# =========================

def find_post(post_id: int):

    return next((p for p in FAKE_SYSTEM["posts"] if p["id"] == post_id), None)

# =========================

# ROUTES

# =========================

@app.route("/", methods=["GET", "POST"])

def login():

    ip = request.remote_addr

    if request.method == "POST":

        data = request.form.to_dict()

        send_event(ip, data, "/login")

        # normal login

        for user in FAKE_SYSTEM["users"]:

            if user["username"] == data.get("username") and user["password"] == data.get("password"):

                session["logged"] = True

                session["role"] = user["role"]

                log_event(f"{user['username']} logged in")

                return redirect(url_for("dashboard"))

        # attack login

        result = engine(ip, str(data))

        if result:

            return result

    return render_template("login.html")

@app.route("/dashboard")

@require_login

def dashboard():

    profile = current_profile()

    if profile["path"] == "XSS" and profile["flags"]["got_cookie"] and not profile["flags"]["used_stolen_session"]:

        return """

        <div class="card">

          <h3>Access Denied</h3>

          <pre>Dashboard requires valid session token</pre>

        </div>

        """

    if profile["path"] == "XSS" and profile["flags"]["used_stolen_session"] and profile["stage"] < 3:

        profile["stage"] = 3

    generate_activity()

    return render_template(

        "dashboard.html",

        logs=LIVE_LOGS,

        role=session.get("role", "guest"),

        stats=FAKE_SYSTEM["stats"]

    )

@app.route("/posts")

@require_login

def posts():

    return render_template("posts.html", posts=FAKE_SYSTEM["posts"])

@app.route("/post/<int:post_id>", methods=["GET", "POST"])

@require_login

def post_detail(post_id: int):

    post = find_post(post_id)

    comment = ""

    if request.method == "POST":

        comment = request.form.get("comment", "")

        send_event(request.remote_addr, {"comment": comment}, f"/post/{post_id}")

        result = engine(request.remote_addr, comment)

        if result:

            return result

    return render_template("post.html", post=post, comment=comment)

@app.route("/comments", methods=["GET", "POST"])

@require_login

@require_stage(1)

def comments():

    comment = ""

    if request.method == "POST":

        comment = request.form.get("comment", "")

        send_event(request.remote_addr, {"comment": comment}, "/comments")

        result = engine(request.remote_addr, comment)

        if result:

            return result

    return render_template("comments.html", comment=comment)

@app.route("/search", methods=["GET", "POST"])

@require_login

@require_stage(1)

def search():

    result = ""

    profile = current_profile()

    if request.method == "POST":

        q = request.form.get("q", "")

        send_event(request.remote_addr, {"query": q}, "/search")

        attack_result = engine(request.remote_addr, q)

        if attack_result:

            return attack_result

        if profile["flags"].get("db_access"):

            result = fake_db_console(q, profile)

        else:

            matches = [p for p in FAKE_SYSTEM["posts"] if q.lower() in p["title"].lower()]

            if matches:

                result = "".join([

                    f"""

                    <div class="card">

                      <h3>{m['title']}</h3>

                      <p>{m['content'][:120]}...</p>

                    </div>

                    """

                    for m in matches

                ])

            elif "union" in q.lower():

                result = """

                <div class="card">

                  <h3>SQL Error</h3>

                  <pre>SQL error near UNION in search.php</pre>

                </div>

                """

            else:

                result = """

                <div class="card">

                  <pre>No matching content found</pre>
                </div>

                """

    return render_template("search.html", result=result)

@app.route("/session-login", methods=["GET", "POST"])

@require_login

@require_stage(1)

def session_login():

    profile = current_profile()

    result = ""

    if request.method == "POST":

        supplied_session = request.form.get("session_id", "")

        send_event(request.remote_addr, {"session_id": supplied_session}, "/session-login")

        if (

            profile["flags"]["got_cookie"]

            and supplied_session == profile["stolen_session"]

        ):

            profile["flags"]["used_stolen_session"] = True

            result = """

            <div class="card">

              <h3>Session Accepted</h3>

              <pre>Admin session restored successfully</pre>

            </div>

            """

        else:

            result = """

            <div class="card">

              <h3>Session Error</h3>

              <pre>Invalid session token</pre>

            </div>

            """

    return f"""

    <html>

      <head>

        <meta charset="UTF-8">

        <title>Session Login</title>

        <link rel="stylesheet" href="/static/style.css">

      </head>

      <body>

        <div class="main" style="margin-left:40px;">

          <h2>Session Login</h2>

          <div class="card">

            <form method="POST">

              <input name="session_id" placeholder="Paste stolen PHPSESSID">

              <button>Use Session</button>

            </form>

          </div>

          {result}

        </div>

      </body>

    </html>

    """

@app.route("/db-login", methods=["GET", "POST"])

@require_login

@require_stage(1)

def db_login():

    profile = current_profile()

    result = ""

    if request.method == "POST":

        host = request.form.get("host", "")

        dbname = request.form.get("dbname", "")

        username = request.form.get("username", "")

        password = request.form.get("password", "")

        send_event(

            request.remote_addr,

            {

                "host": host,

                "dbname": dbname,

                "username": username,

                "password": password

            },

            "/db-login"

        )

        cfg = FAKE_SYSTEM["config"]

        if (

            host == cfg["db_host"]

            and dbname == cfg["db_name"]

            and username == cfg["db_user"]

            and password == cfg["db_pass"]

        ):

            profile["flags"]["db_access"] = True

            result = """

            <div class="card">

              <h3>Database Connection Established</h3>

              <pre>

Host: internal-db.local

Database: wordpress

User: root

Privileges: ALL

              </pre>

            </div>

            <div class="card">

              <h3>Available Tables</h3>

              <table>

                <tr><th>Table</th><th>Rows</th></tr>

                <tr><td>users</td><td>3</td></tr>

                <tr><td>posts</td><td>3</td></tr>

                <tr><td>options</td><td>4</td></tr>

                <tr><td>plugins</td><td>3</td></tr>

                <tr><td>tokens</td><td>2</td></tr>

                <tr><td>payments</td><td>2</td></tr>

              </table>

            </div>

            """

        else:

            result = """

            <div class="card">

              <h3>Connection Failed</h3>

              <pre>Access denied for supplied database credentials</pre>

            </div>

            """

    return render_template("db_login.html", result=result)

@app.route("/gallery")

@require_login

def gallery():

    return render_template("gallery.html")

@app.route("/settings", methods=["GET", "POST"])

@require_login

@require_stage(1)

def settings():

    output = ""

    if request.method == "POST":

        s = request.form.get("site_name", "")

        send_event(request.remote_addr, {"setting": s}, "/settings")

        result = engine(request.remote_addr, s)

        if result:

            return result

        output = "Saved"

    return render_template("settings.html", output=output)

@app.route("/upload", methods=["GET", "POST"])

@require_login

@require_stage(5)

def upload():

    msg = ""

    if request.method == "POST":

        f = request.files.get("file")

        if f:

            send_event(request.remote_addr, {"file": f.filename}, "/upload")

            result = engine(request.remote_addr, f.filename)

            if result:

                return result

            msg = "Plugin installed successfully"

    return render_template("upload.html", msg=msg, plugins=FAKE_SYSTEM["plugins"])

@app.route("/files")

@require_login

@require_stage(1)

def files():

    return render_template("files.html", files=VISIBLE_FILES)

@app.route("/file")

@require_login

@require_stage(1)

def file_view():

    name = request.args.get("name", "")

    send_event(request.remote_addr, {"file": name}, "/file", "GET")

    if name in FAKE_FILES:

        return f"<pre>{FAKE_FILES[name]}</pre>"

    result = engine(request.remote_addr, name)

    if result:

        return result

    return "<pre>File not found</pre>", 404

@app.route("/page")

@require_login

@require_stage(1)

def page():

    f = request.args.get("file", "")

    send_event(request.remote_addr, {"file": f}, "/page", "GET")

    if f in FAKE_FILES:

        return f"<pre>{FAKE_FILES[f]}</pre>"

    result = engine(request.remote_addr, f)

    if result:

        return result

    return "Not found"

#@app.route("/uploads/shell.php")

#@require_login

#@require_stage(6)

#def uploaded_shell():

   # return "#""

    #<div class="card">

     # <h3>Shell Output</h3>

      #<pre>

#$ whoami

#www-data

#$ pwd

#/var/www/html

#$ sudo -l

#(ALL) NOPASSWD: ALL

#Root Access Granted

 #     </pre>

  #  </div>

   # ""#"
import time
from flask import session, request, redirect, url_for

@app.route("/uploads/shell.php")
@require_login
@require_stage(6)
def uploaded_shell():
    # 1. إعداد المسار الافتراضي في الجلسة
    if 'current_dir' not in session:
        session['current_dir'] = "/var/www/html/uploads"
    
    cmd_raw = request.args.get("cmd", "").strip()
    ip = request.remote_addr
    
    # واجهة الشيل (HTML + CSS) - تصميم Terminal حقيقي
    def terminal_style(content, path):
        return f"""
        <html><head><title>Terminal - wp-prod</title>
        <style>
            body {{ background-color: #0c0c0c; color: #00ff41; font-family: 'Courier New', monospace; padding: 20px; font-size: 14px; line-height: 1.5; }}
            .header {{ color: #444; border-bottom: 1px solid #222; padding-bottom: 10px; margin-bottom: 15px; font-size: 12px; }}
            .output {{ white-space: pre-wrap; margin-bottom: 15px; color: #00ff41; }}
            .prompt {{ color: #fff; font-weight: bold; }}
            .path {{ color: #3b82f6; }}
            input {{ background: transparent; color: #fff; border: none; outline: none; width: 60%; font-family: inherit; font-size: 15px; }}
            .success {{ color: #fbbf24; font-weight: bold; }}
            .error {{ color: #ff4444; }}
        </style>
        </head><body>
            <div class="header">Linux wp-prod 5.15.0-101-generic #111-Ubuntu SMP x86_64 | User: www-data</div>
            {content}
            <form action="/uploads/shell.php" method="GET">
                <span class="prompt">www-data@wp-prod</span>:<span class="path">{path}</span>$ 
                <input name="cmd" autofocus autocomplete="off">
            </form>
        </body></html>
        """

    if not cmd_raw:
        return terminal_style("<div class='output'>Bash v5.1.4(1) - Interactive Web Shell ready.</div>", session['current_dir'])

    # تسجيل في الـ API والـ Logs
    send_event(ip, {"shell_command": cmd_raw}, "/uploads/shell.php", "GET")
    log_event(f"[SHELL] {ip} executed: {cmd_raw}")

    # تحويل الأمر لصغير لمعالجته بسهولة
    cmd_parts = cmd_raw.split()
    base_cmd = cmd_parts[0].lower()
    output = ""

    # --- محرك الأوامر الشامل (Mega Command Engine) ---

    # 1. التنقل (CD)
    if base_cmd == "cd":
        if len(cmd_parts) > 1:
            target = cmd_parts[1]
            if target == "..":
                session['current_dir'] = "/".join(session['current_dir'].rstrip("/").split("/")[:-1]) or "/"
            elif target == "/" or target == "~":
                session['current_dir'] = "/var/www/html"
            else:
                session['current_dir'] = (session['current_dir'].rstrip("/") + "/" + target).replace("//", "/")
        return redirect(url_for('uploaded_shell'))

    # 2. ثغرة الـ Root (sudo vim)
    elif "sudo" in cmd_raw and "vim" in cmd_raw:
        session['current_dir'] = "/root"
        output = "<span class='success'>[!] VIM Exploit: Dropping into Root Shell...\nWelcome root! Your session has been upgraded.</span>"

    # 3. الأوامر الثابتة والمتغيرة
    else:
        # مصفوفة الأوامر (تأكدنا من وجود كل شيء)
        all_cmds = {
            "whoami": "www-data",
            "id": "uid=33(www-data) gid=33(www-data) groups=33(www-data),27(sudo)",
            "pwd": session['current_dir'],
            "ls": "config.php  index.php  shell.php  wp-content/  wp-includes/" if "www" in session['current_dir'] else "bin  boot  dev  etc  home  lib  opt  proc  root  run  sbin  sys  tmp  usr  var",
            "ls -la": "total 124\ndrwxr-xr-x 2 www-data www-data 4096 Apr 20 10:00 .\n-rw-r--r-- 1 www-data www-data 1240 Apr 20 10:15 config.php\n-rwxr-xr-x 1 www-data www-data 182  Apr 22 13:02 shell.php",
            "ps aux": "USER       PID  %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND\nroot         1  0.0  0.1  168k  2400 ?        Ss   Apr12   0:02 /sbin/init\nwww-data   124  0.1  0.5  220k  8500 ?        S    10:05   0:01 /usr/sbin/apache2\nmysql      455  0.2  2.1  850k 42000 ?        Ssl  Apr12   0:45 /usr/sbin/mysqld",
            "ifconfig": "eth0: flags=4163<UP,BROADCAST,RUNNING>  inet 10.0.0.2  netmask 255.255.255.0",
            "netstat -ant": "Active Internet Connections\nProto Local Address           Foreign Address         State\ntcp   0.0.0.0:80              0.0.0.0:* LISTEN\ntcp   10.0.0.2:80             10.0.0.15:44321         ESTABLISHED",
            "df -h": "Filesystem      Size  Used Avail Use% Mounted on\n/dev/sda1        40G   12G   26G  32% /",
            "uptime": f" {time.strftime('%H:%M:%S')} up 14 days,  2:45,  1 user",
            "free -m": "              total        used        free      shared  buff/cache   available\nMem:           3940         820        1250         150        1870        2650",
            "history": "1 ls\n2 cat config.php\n3 sudo -l\n4 cd /var/www/html/uploads",
            "sudo -l": "(ALL : ALL) NOPASSWD: /usr/bin/vim, /usr/bin/python3, /usr/bin/tar",
            "cat /etc/passwd": "root:x:0:0:root:/root:/bin/bash\nwww-data:x:33:33:www-data:/var/www:/usr/sbin/nologin\nfinance:x:1001:1001::/home/finance:/bin/bash",
            "cat /etc/hosts": "127.0.0.1 localhost\n10.0.0.5 internal-db.local\n10.0.0.8 backup-srv.local",
            "groups": "www-data sudo cdrom dip plugdev lxd",
            "env": "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin\nUSER=www-data",
            "uname -a": "Linux wp-prod-server 5.15.0-101-generic 111-Ubuntu SMP x86_64",
            "cat config.php": "<?php\ndefine('DB_NAME', 'wordpress');\ndefine('DB_USER', 'root');\ndefine('DB_PASS', 'SuperSecret123');\ndefine('DB_HOST', '10.0.0.5'>",
            "cat .bash_history": "ssh admin@10.0.0.5\nmysql -u root -p'SuperSecret123'\nexit", 
            "route -n": "Kernel IP routing table\nDestination Gateway Genmask Flags Iface\n0.0.0.0 10.0.0.1 0.0.0.0 UG eth0",
            "arp -a": "internal-db.local (10.0.0.5) at 02:42:ac:11:00:05 [ether] on eth0",       
            "env": "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin\nUSER=www-data", 
            "help": "Available: ls, cd, pwd, cat, sudo, id, whoami, ps, netstat, ifconfig, df, free, uptime, history, help, clear"
         }

        # مخرجات خاصة لمجلد الروت
        if session['current_dir'] == "/root":
            all_cmds["ls"] = "total 28\n-rw------- 1 root root 882 Apr 20 11:00 transfer_keys.txt\n-rw-r--r-- 1 root root 120 Apr 20 11:15 server_map.pdf"

        # معالجة cat الديناميكية
        if base_cmd == "cat":
            fname = cmd_parts[1] if len(cmd_parts) > 1 else ""
            if "config" in fname:
                output = "<?php\ndefine('DB_PASS', 'SuperSecret123');\ndefine('DB_HOST', '10.0.0.5');\n?>"
            elif "transfer" in fname and session['current_dir'] == "/root":
                output = "<span class='success'>[!] DECRYPTING DATA...</span>\nBANK_TRANSFER_KEY: JO-992-BANK-X\nENDPOINT: https://swift.internal/api"
            else:
                output = f"<span class='error'>cat: {fname}: Permission denied or not found</span>"
        else:
            # البحث عن النتيجة في القاموس
            output = all_cmds.get(cmd_raw, all_cmds.get(base_cmd, f"<span class='error'>bash: {base_cmd}: command not found</span>"))

    # دمج المخرجات في التصميم
    final_content = f"<div style='color:#888;'>$ {cmd_raw}</div><div class='output'>{output}</div>"
    return terminal_style(final_content, session['current_dir'])
@app.route("/logout")
def logout():
    ip = request.remote_addr
    # 1. تصفير الـ Profile الخاص بهذا الـ IP في الذاكرة
    if ip in profiles:
        profiles[ip] = {
            "stage": 0,
            "path": None,
            "flags": {f: False for f in profiles[ip]["flags"]},
            "stolen_session": "abc123xyz"
        }
    
    # 2. مسح بيانات الجلسة من المتصفح
    session.clear()
    
    log_event(f"User {ip} logged out and session reset.")
    return redirect(url_for("login"))

if __name__== "__main__":

    app.run(host="0.0.0.0", port=80)
