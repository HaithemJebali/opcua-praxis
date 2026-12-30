import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_historie, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"


def test_historie(tmp_path):
    db = str(tmp_path / "historie.db")
    with python_prozess("server.py", cwd=HIER, args=[db]):
        time.sleep(23)                                   # > 100 Werte für Stueck
        rc, out, err = python_ausgabe("client.py", cwd=HIER)
        n = node_opcua_historie(URL, "/2:Abfuellstation/2:Gewicht", 2)
    assert rc == 0, err
    assert "Historizing: True | AccessLevel HistoryRead: True" in out
    assert "EventNotifier der Station: 5" in out
    assert 8 <= int(re.search(r"letzte 2 s: (\d+) Werte", out).group(1)) <= 11
    fuenf = eval(re.search(r"5 Werte bis jetzt: (\[.*\])", out).group(1))
    assert len(fuenf) == 5 and set(fuenf) <= {490.0, 497.0, 504.0}
    m = re.search(r"Stueck, letzte Stunde: (\d+) Werte, ältester (\d+), neuester (\d+)", out)
    assert int(m.group(1)) == 100 and int(m.group(3)) - int(m.group(2)) == 99
    assert int(re.search(r"Ereignisse, letzte 3 s: (\d+)", out).group(1)) >= 4
    assert "Mittelwert je Sekunde: BadNotImplemented" in out
    assert n["status"] == "Good" and 8 <= n["anzahl"] <= 11 and set(n["werte"]) <= {490, 497, 504}

    # Neustart: die Werte von vorher sind noch da
    with python_prozess("server.py", cwd=HIER, args=[db]):
        time.sleep(2)
        rc, out, err = python_ausgabe("client.py", cwd=HIER)
    m = re.search(r"Stueck, letzte Stunde: (\d+) Werte, ältester (\d+), neuester (\d+)", out)
    assert int(m.group(1)) == 100 and int(m.group(2)) > int(m.group(3))   # ältester stammt aus dem ersten Lauf
