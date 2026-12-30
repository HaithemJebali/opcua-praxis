"""Kapitel 15: eine UADP-Nachricht roh empfangen und ihren Kopf zeigen."""
import socket
import struct
import sys

GRUPPE, PORT = "239.0.0.1", 4850

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("", PORT))
s.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, struct.pack("4sl", socket.inet_aton(GRUPPE), socket.INADDR_ANY))
s.settimeout(5)
daten, absender = s.recvfrom(65535)
print(f"{len(daten)} Bytes von {absender[0]}")
print(" ".join(f"{b:02x}" for b in daten))
kopf = daten[0]
print(f"UADP-Version {kopf & 0x0F}, PublisherId vorhanden: {bool(kopf & 0x10)}, "
      f"GroupHeader: {bool(kopf & 0x20)}, PayloadHeader: {bool(kopf & 0x40)}, "
      f"ExtendedFlags1: {bool(kopf & 0x80)}")
sys.exit(0)
