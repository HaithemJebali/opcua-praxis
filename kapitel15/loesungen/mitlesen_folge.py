"""Kapitel 15, Übungen 1 und 3: Nachrichten zählen und die SequenceNumber prüfen.

Kopf der Nachricht (Teil 14, Abschnitt 7.2.4.4.2) bei diesem Publisher:
  Byte 0      UADPFlags          f1
  Byte 1      ExtendedFlags1     01  (PublisherId ist UInt16)
  Byte 2-3    PublisherId        UInt16
  Byte 4      GroupFlags         0f  (WriterGroupId, GroupVersion, NetworkMessageNumber, SequenceNumber)
  Byte 5-6    WriterGroupId      UInt16
  Byte 7-10   GroupVersion       UInt32
  Byte 11-12  NetworkMessageNumber UInt16
  Byte 13-14  SequenceNumber     UInt16
"""
import socket
import struct
import sys
import time

GRUPPE, PORT = "239.0.0.1", 4850
DAUER = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("", PORT))
s.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, struct.pack("4sl", socket.inet_aton(GRUPPE), socket.INADDR_ANY))
s.settimeout(1)
folge = []
ende = time.monotonic() + DAUER
while time.monotonic() < ende:
    try:
        daten, _ = s.recvfrom(65535)
    except socket.timeout:
        continue
    assert daten[0] == 0xF1 and daten[4] == 0x0F, daten[:5].hex()
    folge.append(struct.unpack_from("<H", daten, 13)[0])
luecken = [(a, b) for a, b in zip(folge, folge[1:]) if b != (a + 1) % 65536]
print(f"{len(folge)} Nachrichten in {DAUER:.0f} s, SequenceNumber von {folge[0]} bis {folge[-1]}, Lücken: {luecken}")
