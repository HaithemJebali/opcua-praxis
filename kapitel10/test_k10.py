import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_abo, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"


def zahl(out, muster):
    return int(re.search(muster, out).group(1))


def test_client():
    with python_prozess("server.py", cwd=HIER):
        rc, out, err = python_ausgabe("client.py", cwd=HIER, timeout=150)
    assert rc == 0, err
    assert 9 <= zahl(out, r"Warteschlange 1: (\d+) Meldungen") <= 12          # etwa 2 je Sekunde
    assert 40 <= zahl(out, r"Warteschlange 0: (\d+) Meldungen") <= 52         # jede Änderung
    assert 40 <= zahl(out, r"Abtastung 1000 ms, Warteschlange 0: (\d+)") <= 52
    totband = re.search(r"Totband 1,0 g: (\d+) Meldungen, Sprünge \[(.*)\]", out)
    assert 7 <= int(totband.group(1)) <= 10 and "1.2" in totband.group(2)
    assert 40 <= zahl(out, r"Prozent-Totband 10 %: (\d+)") <= 52              # nicht umgesetzt
    assert 35 <= zahl(out, r"Warteschlange 50 -> (\d+) Werte") <= 50
    assert zahl(out, r"Warteschlange 1 -> (\d+) Werte") == 2
    assert len(eval(re.search(r"Laeuft-Meldungen: (\[.*\])", out).group(1))) >= 3


def test_gegenprobe_node_opcua():
    with python_prozess("server.py", cwd=HIER):
        mit = node_opcua_abo(URL, "/2:Abfuellstation/2:Gewicht", 5, 100, 1.0)
        ohne = node_opcua_abo(URL, "/2:Abfuellstation/2:Gewicht", 5, 100)
    sprung = {round(b - a, 1) for a, b in zip(mit["werte"], mit["werte"][1:])}
    assert 1.2 in sprung and all(s == 1.2 or s < 0 for s in sprung)
    assert 8 <= ohne["anzahl"] <= 12                                          # Warteschlange 1
