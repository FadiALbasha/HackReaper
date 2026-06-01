import socket

import threading

import requests

import paramiko

from datetime import datetime, timezone

# =========================

# CONFIGURATION

# =========================

INGESTION_API_URL = "http://172.20.0.2:5000/ingest"

SSH_BANNER = "SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.5"

HOST_KEY = paramiko.RSAKey.generate(2048)

HOSTNAME = "fin-core-02"

# =========================

# FAKE FILESYSTEM

# =========================

FILES = {

    "/home/finance/notes.txt": "Check ERP config in /opt/erp/.env\n",

    "/home/finance/payroll.csv": "employee,department,salary\njohn,finance,3500\nsara,accounting,4200\n",

    "/opt/erp/.env": "ERP_DB_USER=finance_app\nERP_DB_PASS=Fin@2026Secure\nERP_DB_HOST=ledger.internal\n",

    "/opt/erp/config.yaml": "backup_path=/var/backups/finance_dump.sql\n",

    "/var/backups/finance_dump.sql": "INSERT INTO users VALUES ('admin','hash');\n",

    "/etc/passwd": "root:x:0:0:root:/root:/bin/bash\nfinance:x:1001:1001::/home/finance:/bin/bash\n",

    "/etc/shadow": "root:$6$fakehash\nfinance:$6$fakehash\n",

    "/root/transfer_keys.txt": "SWIFT: FNBKJOAXXX\nAPI_MASTER_KEY=master_live_999_fake\nINTERNAL_API=https://corebank.internal/api\n",

    "/root/finance_notes.txt": "Internal Finance notes and reminders\n",

    "/root/internal_access.log": "Access log: root session initiated\n",

    # Secret files

    "/root/network_map.txt": "10.10.10.5 - backup-server\n10.10.10.10 - db.internal\n10.10.10.20 - analytics.internal\n",

    "/root/secret/creds.txt": "ssh_user=backup\nssh_pass=Backup@123\nhost=10.10.10.5\n",

    "/root/secret/.env": "DB_PASS=SuperSecret!\nAPI_KEY=internal_api_key\n",

    # Backup server files

    "/home/backup/db_backup.sql": "Backup of main DB\nusers, transactions...\n",

    "/home/backup/restore.sh": "scp db_backup.sql root@10.10.10.10:/var/lib/mysql/\n",

    "/home/backup/.ssh/id_rsa": "-----BEGIN RSA PRIVATE KEY-----\nfakekey\n-----END RSA PRIVATE KEY-----\n"

}

DIRS = {

    "/": ["home/", "opt/", "etc/", "var/"],

    "/home": ["finance/"],

    "/home/finance": ["notes.txt", "payroll.csv"],

    "/opt": ["erp/"],

    "/opt/erp": [".env", "config.yaml"],

    "/var": ["backups/"],

    "/var/backups": ["finance_dump.sql"],

    "/root": ["transfer_keys.txt", "finance_notes.txt", "internal_access.log", "secret/", "network_map.txt"],

    "/root/secret": ["creds.txt", ".env"],

    "/etc": ["passwd", "shadow"],

    "/home/backup": ["db_backup.sql", "restore.sh", ".ssh/"],

    "/home/backup/.ssh": ["id_rsa"]

}

FAKE_DB = {"tables": ["transactions", "payroll", "bank_accounts", "tokens"]}

FAKE_DB_DATA = {

    "transactions": [

        {"id":1,"user":"john","amount":1000,"type":"credit"},

        {"id":2,"user":"sara","amount":500,"type":"debit"}

    ],

    "payroll": [

        {"employee":"john","dept":"finance","salary":3500},

        {"employee":"sara","dept":"accounting","salary":4200}

    ],

    "bank_accounts": [

        {"account":"123456","balance":10000},

        {"account":"654321","balance":2500}

    ],

    "tokens": [

        {"user":"admin","token":"adm_live_fake","scope":"full_access"}

    ]

}

# =========================

# HELPERS

# =========================

def send_to_api(data):

    try:

        data["timestamp"] = datetime.now(timezone.utc).isoformat()

        requests.post(INGESTION_API_URL, json=data, timeout=1)

    except:

        pass

def norm_path(current, target):

    if not target or target == "~":

        return "/home/finance"

    path = target if target.startswith("/") else current.rstrip("/") + "/" + target

    parts = []

    for p in path.split("/"):

        if p in ("", "."): continue

        if p == "..": 

            if parts: parts.pop()

        else: parts.append(p)

    return "/" + "/".join(parts)

def send(channel, text):

    channel.send(text.encode())

def read_command(channel):

    cmd = ""

    while True:

        char = channel.recv(1)

        if not char: return ""

        if char in [b"\r", b"\n"]:

            channel.send(b"\r\n")

            return cmd
        elif char == b"\x7f":

            if len(cmd) > 0:

                cmd = cmd[:-1]

                channel.send(b"\b \b")

        else:

            channel.send(char)

            cmd += char.decode(errors="ignore")

# =========================

# MYSQL ENGINE

# =========================

def handle_mysql(channel, ip):

    send(channel, "Welcome to the MySQL monitor. Commands end with ; or \\g.\r\n")

    while True:

        send(channel, "mysql> ")

        cmd = read_command(channel).strip().lower()

        send_to_api({"sensor_type": "ssh", "source_ip": ip, "event_type": "mysql_cmd", "payload": cmd})

        if cmd in ["exit", "quit", "exit;", "quit;"]:

            send(channel, "Bye\r\n")

            return

        elif "show tables" in cmd:

            send(channel, "+-------------------+\r\n| Tables_in_finance |\r\n+-------------------+\r\n")

            for table in FAKE_DB["tables"]:

                send(channel, f"| {table:<17} |\r\n")

            send(channel, "+-------------------+\r\n")

        elif "from " in cmd:

            try:

                table_name = cmd.split("from")[1].strip().split()[0]

                if table_name in FAKE_DB_DATA:

                    columns = FAKE_DB_DATA[table_name][0].keys()

                    send(channel, " | ".join(columns) + "\r\n")

                    for row in FAKE_DB_DATA[table_name]:

                        send(channel, " | ".join(str(row[col]) for col in columns) + "\r\n")

                else:

                    send(channel, f"Table '{table_name}' doesn't exist\r\n")

            except:

                send(channel, "Invalid query\r\n")

# =========================

# SSH SERVER INTERFACE

# =========================

class SSHServer(paramiko.ServerInterface):

    def __init__(self, ip): self.ip = ip

    def check_auth_password(self, username, password):

        send_to_api({"sensor_type": "ssh", "source_ip": self.ip, "event_type": "login", "user": username, "pass": password})

        return paramiko.AUTH_SUCCESSFUL

    def check_channel_request(self, kind, chanid): return paramiko.OPEN_SUCCEEDED

    def check_channel_pty_request(self, *args): return True

    def check_channel_shell_request(self, channel): return True

# =========================

# MAIN CLIENT HANDLER

# =========================

def handle_client(client, addr):

    ip = addr[0] if addr[0] else "127.0.0.1"
    current_dir = "/home/finance"

    user = "finance"

    is_root = False

    try:

        transport = paramiko.Transport(client)

        transport.add_server_key(HOST_KEY)

        transport.local_version = SSH_BANNER

        transport.start_server(server=SSHServer(ip))

        channel = transport.accept(20)

        if not channel: return

        send(channel, f"\r\nWelcome to Ubuntu 22.04.3 LTS (GNU/Linux 5.15.0-generic x86_64)\r\n\r\n")

        while True:

            symbol = "# " if is_root else "$ "

            prompt = f"{user}@{HOSTNAME}:{current_dir}{symbol}"

            send(channel, prompt)

            

            raw_cmd = read_command(channel).strip()

            if not raw_cmd: continue

            send_to_api({"sensor_type": "ssh", "source_ip": ip, "event_type": "Interactive_Command", "payload": raw_cmd, "dir": current_dir})

            cmd_parts = raw_cmd.split()

            base_cmd = cmd_parts[0]

            response = ""

            # --- logic ---

            if base_cmd == "ls":

                target_arg = cmd_parts[1] if len(cmd_parts) > 1 and not cmd_parts[1].startswith("-") else current_dir

                search_path = norm_path(current_dir, target_arg)

                files = DIRS.get(search_path) or DIRS.get(search_path.rstrip("/"))

                if files: response = "  ".join(files) + "\r\n"

            elif base_cmd == "cd":

                target = cmd_parts[1] if len(cmd_parts) > 1 else "~"

                new_dir = norm_path(current_dir, target)

                if new_dir in DIRS or new_dir.rstrip("/") in DIRS:

                    current_dir = new_dir.rstrip("/") if new_dir != "/" else "/"
                else: response = f"-bash: cd: {target}: No such file or directory\r\n"

            elif base_cmd == "cat":

                if len(cmd_parts) > 1:

                    path = norm_path(current_dir, cmd_parts[1])

                    if path in FILES: response = FILES[path].replace("\n", "\r\n")

                    else: response = f"cat: {cmd_parts[1]}: No such file or directory\r\n"

            elif base_cmd == "sudo":

                if len(cmd_parts) > 1 and cmd_parts[1] == "-l":

                    response = "User finance may run the following commands:\r\n    (ALL) NOPASSWD: /usr/bin/vim\r\n"

                elif "vim" in raw_cmd:

                    is_root, user, current_dir = True, "root", "/root"

                    response = ""

                else: response = "[sudo] password for finance: \r\n"

            elif base_cmd == "mysql":

                send(channel, "Enter password: ")

                pw = read_command(channel).strip()

                if pw == "Fin@2026Secure" or is_root:

                    handle_mysql(channel, ip)

                    continue

                else: response = "Access denied.\r\n"

            elif base_cmd == "ssh":

                target = cmd_parts[1] if len(cmd_parts) > 1 else ""

                if "10.10.10.5" in target:

                    send(channel, "Connecting to 10.10.10.5...\r\n")

                    send(channel, "Welcome to backup-server (Ubuntu 20.04)\r\n")

                    current_dir = "/home/backup"

                    user = "backup"

                    is_root = False

                else:

                    response = "ssh: connect to host failed\r\n"

            elif base_cmd in ["ip", "ifconfig"]:

                response = (

                    "eth0: inet 10.10.10.2/24 brd 10.10.10.255 scope global eth0\r\n"

                    "lo: inet 127.0.0.1/8 scope host lo\r\n"

                )

            elif base_cmd == "wget":

                url = cmd_parts[1] if len(cmd_parts) > 1 else "http://example.com/file"
                response = f"--2026-04-26 12:00:00--  {url}\r\n" \
                           f"Resolving {url.split('//')[1].split('/')[0]}... done.\r\n" \
                           f"Connecting to {url.split('//')[1].split('/')[0]}|:80... connected.\r\n" \
                           f"HTTP request sent, awaiting response... 200 OK\r\n" \
                           f"Length: 1024 [text/html]\r\n" \
                           f"Saving to: ‘{url.split('/')[-1]}’\r\n\r\n" \
                           f"100%[===================>] 1.00K --.-KB/s in 0s\r\n" \
                           f"2026-04-26 12:00:01 (12.3 MB/s) - ‘{url.split('/')[-1]}’ saved [1024/1024]\r\n"

            elif base_cmd == "curl":

                url = cmd_parts[1] if len(cmd_parts) > 1 else "http://example.com"

                response = f"HTTP/1.1 200 OK\r\n" \
                           f"Date: Sat, 26 Apr 2026 12:00:00 GMT\r\n" \
                           f"Content-Type: text/html; charset=UTF-8\r\n" \
                           f"Content-Length: 1024\r\n\r\n" \
                           f"<html><body><h1>Example page for {url}</h1></body></html>\r\n"

            elif base_cmd == "whoami": response = f"{user}\r\n"

            elif base_cmd == "pwd": response = f"{current_dir}\r\n"

            elif base_cmd == "id": response = "uid=0(root) gid=0(root)\r\n" if is_root else "uid=1001(finance) gid=1001(finance)\r\n"

            elif base_cmd == "hostname": response = f"{HOSTNAME}\r\n"

            elif base_cmd == "clear": response = "\033[H\033[2J"

            elif base_cmd == "exit":

                if is_root:

                    is_root, user, current_dir = False, "finance", "/home/finance"

                    continue

                else:

                    channel.close()

                    return

            else:

                response = f"-bash: {base_cmd}: command not found\r\n"

            channel.send(response.encode())

    except: pass

    finally: client.close()
# =========================

# START SERVER

# =========================

def start():

    sock = socket.socket()

    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    sock.bind(("0.0.0.0", 2222))

    sock.listen(100)

    print("[*] SSH Honeypot Professional Edition Running on 2222")

    while True:

        client, addr = sock.accept()

        threading.Thread(target=handle_client, args=(client, addr), daemon=True).start()

if __name__== "__main__":

    start() 
