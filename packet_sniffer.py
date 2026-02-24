from scapy.all import AsyncSniffer, IP, IPv6, TCP, UDP
import time
import ipaddress
from collections import defaultdict
from blockchain import Blockchain

traffic_data = {
    "Normal": 0,
    "Attack": 0
}

blocked_ips = set()
packet_count = 0
start_time = time.time()

# Track suspicious behavior
syn_tracker = defaultdict(int)

sniffer = None
blockchain = Blockchain()


def is_private_ip(ip):
    try:
        return ipaddress.ip_address(ip).is_private
    except:
        return False


def analyze_packet(packet):
    global traffic_data, blocked_ips, packet_count

    packet_count += 1
    src_ip = None

    if IP in packet:
        src_ip = packet[IP].src
    elif IPv6 in packet:
        src_ip = packet[IPv6].src

    if not src_ip:
        return

    # Always allow private IPs
    if is_private_ip(src_ip):
        traffic_data["Normal"] += 1
        return

    # Detect SYN flood (more realistic)
    if TCP in packet and packet[TCP].flags == "S":
        syn_tracker[src_ip] += 1

        if syn_tracker[src_ip] > 20:
            traffic_data["Attack"] += 1
            blocked_ips.add(src_ip)
            blockchain.add_block(f"SYN Flood detected from {src_ip}")
            return

    # Detect excessive UDP traffic
    if UDP in packet:
        syn_tracker[src_ip] += 1

        if syn_tracker[src_ip] > 50:
            traffic_data["Attack"] += 1
            blocked_ips.add(src_ip)
            blockchain.add_block(f"UDP Flood detected from {src_ip}")
            return

    # Otherwise treat as normal internet traffic
    traffic_data["Normal"] += 1


def start_sniffing(interface):
    global sniffer

    if sniffer is None:
        sniffer = AsyncSniffer(
            iface=interface,
            prn=analyze_packet,
            store=False
        )
        sniffer.start()


def get_traffic_data():
    return traffic_data


def get_blocked_ips():
    return list(blocked_ips)


def get_packet_rate():
    global packet_count, start_time

    elapsed = time.time() - start_time
    if elapsed <= 0:
        return 0

    return round(packet_count / elapsed, 2)


def get_blockchain_logs():
    return blockchain.export_logs()