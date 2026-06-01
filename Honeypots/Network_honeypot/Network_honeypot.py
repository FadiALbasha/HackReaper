#!/usr/bin/env python3

from __future__ import annotations
import argparse
import ipaddress
import json
import os
import socket
import time
from collections import defaultdict, deque
from contextlib import suppress
from datetime import datetime
from typing import Any
from urllib.parse import urlparse
import requests

try:
    from scapy.all import ARP, ICMP, IP, TCP, UDP, Raw, sniff
    SCAPY_AVAILABLE = True
except Exception:
    SCAPY_AVAILABLE = False

INGESTION_API_URL = os.getenv("INGESTION_API_URL", "http://172.20.0.2:5000/ingest")
SENSOR_NAME = os.getenv("SENSOR_NAME", "network-discovery-full")

def utc_now() -> str:
    return datetime.utcnow().isoformat()

def service_name(port: int) -> str:
    services = {
        21: "ftp", 22: "ssh", 23: "telnet", 25: "smtp", 53: "dns",
        80: "http", 443: "https", 445: "smb", 3306: "mysql", 5000: "api", 8080: "http-alt"
    }
    return services.get(port, "unknown")

def parse_api_target(api_url: str) -> tuple[str | None, int | None]:
    try:
        parsed = urlparse(api_url)
        host = parsed.hostname
        if not host: return None, None
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        try:
            ip = socket.gethostbyname(host)
        except: ip = host
        return ip, port
    except: return None, None

def send_to_api(data: dict[str, Any]) -> None:
    try:
        data["timestamp"] = utc_now()
        requests.post(INGESTION_API_URL, json=data, timeout=1)
    except Exception:
        pass

# --- تعديل دالة الإرسال لتطابق الهيكل المطلوب ---
def emit_event(
    source_ip: str,
    event_type: str,
    payload: str,
    destination_ip: str | None = None,
    destination_port: int | None = None,
    protocol: str | None = None,
    service: str | None = None,
    recon_type: str | None = None,
    watched_honeypot: str | None = None,
    extra: dict[str, Any] | None = None,
) -> None:
    event: dict[str, Any] = {
        "sensor_type": "network",
        "sensor_name": SENSOR_NAME,
        "source_ip": source_ip,
        "event_type": event_type,
        "payload": payload,
        "command": payload, # إرسال الـ payload كـ command للتوثيق
        "destination_ip": destination_ip,
        "protocol": protocol,
    }

    if destination_port is not None: event["destination_port"] = destination_port
    if service: event["service"] = service
    if recon_type: event["recon_type"] = recon_type
    if watched_honeypot: event["watched_honeypot"] = watched_honeypot
    
    if extra: event.update(extra)

    print(json.dumps(event, ensure_ascii=False), flush=True)
    send_to_api(event)

class ReconState:
    def __init__(self, monitor_cidr, watched, api_url, port_scan_threshold, host_sweep_threshold, window_seconds, dedupe_seconds, ignore_sources):
        self.monitor_net = ipaddress.ip_network(monitor_cidr, strict=False)
        self.watched = watched
        self.api_ip, self.api_port = parse_api_target(api_url)
        self.port_scan_threshold = port_scan_threshold
        self.host_sweep_threshold = host_sweep_threshold
        self.window_seconds = window_seconds
        self.dedupe_seconds = dedupe_seconds
        self.tcp_ports_by_src_dst = defaultdict(deque)
        self.hosts_by_src_port = defaultdict(deque)
        self.arp_targets_by_src = defaultdict(deque)
        self.icmp_targets_by_src = defaultdict(deque)
        self.last_emit = {}
        self.ignore_sources = set(ignore_sources)
        with suppress(Exception):
            gateway = ipaddress.ip_address(int(self.monitor_net.network_address) + 1)
            self.ignore_sources.add(str(gateway))

    def in_scope(self, ip: str) -> bool:
        with suppress(Exception): return ipaddress.ip_address(ip) in self.monitor_net
        return False

    def should_process_pair(self, src_ip: str, dst_ip: str) -> bool:
        return self.in_scope(src_ip) or self.in_scope(dst_ip)

    def cleanup(self, q: deque, now: float) -> None:
        cutoff = now - self.window_seconds
        while q and q[0][0] < cutoff: q.popleft()
    def should_emit(self, key: tuple, cooldown: int | None = None) -> bool:
        now = time.time()
        cooldown = cooldown if cooldown is not None else self.dedupe_seconds
        if now - self.last_emit.get(key, 0) >= cooldown:
            self.last_emit[key] = now
            return True
        return False

    def is_own_api_traffic(self, src_ip, src_port, dst_ip, dst_port) -> bool:
        if not self.api_ip or not self.api_port: return False
        return (src_ip in self.ignore_sources and dst_ip == self.api_ip and dst_port == self.api_port) or \
               (src_ip == self.api_ip and src_port == self.api_port and dst_ip in self.ignore_sources)

    def watched_label(self, dst_ip, dst_port=None) -> str | None:
        for item in self.watched:
            if item["ip"] == dst_ip:
                ports = item.get("ports", set())
                if dst_port is None or not ports or dst_port in ports: return item["label"]
        return None

    def record_arp(self, src_ip, target_ip):
        if not self.should_process_pair(src_ip, target_ip): return
        now = time.time()
        q = self.arp_targets_by_src[src_ip]
        q.append((now, target_ip))
        self.cleanup(q, now)
        targets = sorted({t for _, t in q})
        watched = self.watched_label(target_ip)
        if watched and self.should_emit(("arp_p", src_ip, target_ip), 20):
            emit_event(src_ip, "honeypot_probe", f"arp_probe watched={watched} target={target_ip}", target_ip, protocol="arp", recon_type="arp_probe", watched_honeypot=watched)
        if len(targets) >= self.host_sweep_threshold and self.should_emit(("arp_s", src_ip), 45):
            emit_event(src_ip, "recon_scan", f"arp_sweep targets={len(targets)}", protocol="arp", recon_type="arp_sweep", extra={"targets_count": len(targets), "sample_targets": targets[:20]})

    def record_icmp_echo(self, src_ip, dst_ip):
        if not self.should_process_pair(src_ip, dst_ip): return
        now = time.time()
        q = self.icmp_targets_by_src[src_ip]
        q.append((now, dst_ip))
        self.cleanup(q, now)
        targets = sorted({t for _, t in q})
        watched = self.watched_label(dst_ip)
        if watched and self.should_emit(("icmp_p", src_ip, dst_ip), 20):
            emit_event(src_ip, "honeypot_probe", f"icmp_echo_probe watched={watched} target={dst_ip}", dst_ip, protocol="icmp", recon_type="icmp_echo_probe", watched_honeypot=watched)
        if len(targets) >= self.host_sweep_threshold and self.should_emit(("icmp_s", src_ip), 45):
            emit_event(src_ip, "recon_scan", f"icmp_ping_sweep targets={len(targets)}", protocol="icmp", recon_type="icmp_ping_sweep", extra={"targets_count": len(targets), "sample_targets": targets[:20]})

    def record_tcp_syn(self, src_ip, src_port, dst_ip, dst_port):
        if self.is_own_api_traffic(src_ip, src_port, dst_ip, dst_port): return
        if not self.should_process_pair(src_ip, dst_ip): return
        now = time.time()
        watched = self.watched_label(dst_ip, dst_port)
        if watched and self.should_emit(("tcp_p", src_ip, dst_ip, dst_port), 15):
            emit_event(src_ip, "honeypot_probe", f"tcp_syn_probe watched={watched} dst={dst_ip}:{dst_port}", dst_ip, dst_port, "tcp", service_name(dst_port), "tcp_syn_probe", watched)
        
        q = self.tcp_ports_by_src_dst[(src_ip, dst_ip)]
        q.append((now, dst_port))
        self.cleanup(q, now)
        ports = sorted({p for _, p in q})
        if len(ports) >= self.port_scan_threshold and self.should_emit(("tcp_scan", src_ip, dst_ip), 45):
            emit_event(src_ip, "recon_scan", f"tcp_port_scan dst={dst_ip} ports={ports[:40]} count={len(ports)}", dst_ip, protocol="tcp", recon_type="tcp_port_scan", extra={"ports_count": len(ports), "sample_ports": ports[:40]})

class PacketProcessor:
    def __init__(self, state: ReconState): self.state = state
    def handle(self, pkt):
        try:
            if pkt.haslayer(ARP): self.handle_arp(pkt)
            elif pkt.haslayer(IP): self.handle_ip(pkt)
        except: pass
    def handle_arp(self, pkt):
        arp = pkt[ARP]
        if int(arp.op) == 1 and str(arp.psrc) != "0.0.0.0": self.state.record_arp(str(arp.psrc), str(arp.pdst))
    def handle_ip(self, pkt):
        ip = pkt[IP]
        if not self.state.should_process_pair(str(ip.src), str(ip.dst)): return
        if pkt.haslayer(ICMP) and int(pkt[ICMP].type) == 8: self.state.record_icmp_echo(str(ip.src), str(ip.dst))
        elif pkt.haslayer(TCP):
            tcp = pkt[TCP]
            if (int(tcp.flags) & 0x02) and not (int(tcp.flags) & 0x10): # SYN only
                self.state.record_tcp_syn(str(ip.src), int(tcp.sport), str(ip.dst), int(tcp.dport))

def main():
    args = build_parser().parse_args()
    global SENSOR_NAME, INGESTION_API_URL
    SENSOR_NAME, INGESTION_API_URL = args.sensor_name, args.api_url
    if not SCAPY_AVAILABLE: return 1
    watched = [parse_watch(item) for item in args.watch]
    state = ReconState(args.monitor_cidr, watched, args.api_url, args.port_scan_threshold, args.host_sweep_threshold, args.window_seconds, args.dedupe_seconds, args.ignore_source)
    processor = PacketProcessor(state)
    print(f"[*] Recon Sensor Started on {args.iface}...", flush=True)
    sniff(iface=args.iface, filter="arp or icmp or tcp", prn=processor.handle, store=False)
    return 0

def parse_ports(v): return sorted(set(int(i.strip()) for i in v.split(",") if i.strip()))
def parse_watch(v):
    l_h, p_t = v.rsplit(":", 1)
    l, h = l_h.split("=", 1)
    try: ip = socket.gethostbyname(h)
    except: ip = h
    return {"label": l, "host": h, "ip": ip, "ports": set(parse_ports(p_t))}

def build_parser():
    p = argparse.ArgumentParser()
    p.add_argument("--api-url", default=INGESTION_API_URL)
    p.add_argument("--sensor-name", default=SENSOR_NAME)
    p.add_argument("--iface", required=True)
    p.add_argument("--monitor-cidr", default="172.20.0.0/24")
    p.add_argument("--watch", action="append", default=[])
    p.add_argument("--port-scan-threshold", type=int, default=5)
    p.add_argument("--host-sweep-threshold", type=int, default=5)
    p.add_argument("--window-seconds", type=int, default=60)
    p.add_argument("--dedupe-seconds", type=int, default=30)
    p.add_argument("--ignore-source", action="append", default=[])
    return p

if __name__== "__main__":
    with suppress(KeyboardInterrupt): main()
