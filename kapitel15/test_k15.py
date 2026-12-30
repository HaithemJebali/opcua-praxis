import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import HIER as LABOR, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))


def test_python_subscriber():
    with python_prozess("publisher.py", cwd=HIER):
        rc, out, err = python_ausgabe("subscriber.py", cwd=HIER, args=["opc.udp://239.0.0.1:4850", "5"])
    assert rc == 0, err
    m = re.search(r"Empfangen: (\d+) Nachrichten, Stueck von (\d+) bis (\d+), zuletzt Gewicht ([\d.]+), Laeuft True", out)
    assert m and 8 <= int(m.group(1)) <= 11 and int(m.group(3)) - int(m.group(2)) == int(m.group(1)) - 1


def test_open62541_subscriber():
    with python_prozess("publisher.py", cwd=HIER):
        r = subprocess.run([os.path.join(LABOR, "c", "pubsub_empfang"), "opc.udp://239.0.0.1:4850", "4"],
                           capture_output=True, text=True, timeout=30)
    zeilen = [json.loads(z) for z in r.stdout.splitlines() if z.startswith("{")]
    zeilen = [z for z in zeilen if z["stueck"] > 0]                  # Startwerte vor dem ersten Schritt
    assert len(zeilen) >= 6
    for a, b in zip(zeilen, zeilen[1:]):
        assert b["stueck"] == a["stueck"] + 1
    for z in zeilen:
        assert z["gewicht"] == 495.0 + z["stueck"] % 10 and z["laeuft"] is True


def test_uadp_kopf():
    with python_prozess("publisher.py", cwd=HIER):
        rc, out, err = python_ausgabe("mitlesen.py", cwd=HIER)
    assert rc == 0, err
    hexa = out.splitlines()[1].split()
    assert hexa[:6] == ["f1", "01", "0a", "00", "0f", "64"]           # Flags, UInt16-PublisherId 10, WriterGroupId 100
    assert "UADP-Version 1, PublisherId vorhanden: True, GroupHeader: True, PayloadHeader: True" in out
