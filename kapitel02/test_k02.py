import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_lesen, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"


def test_client_liest_steigende_stueckzahl():
    with python_prozess("server.py", cwd=HIER):
        rc, out, err = python_ausgabe("client.py", cwd=HIER)
    assert rc == 0, err
    werte = [int(x) for x in re.findall(r"Stück: (\d+)", out)]
    assert len(werte) == 3
    assert werte == sorted(werte) and werte[-1] > werte[0]


def test_gegenprobe_node_opcua():
    with python_prozess("server.py", cwd=HIER):
        r = node_opcua_lesen(URL, "/2:Abfuellstation/2:Stueck")
    assert r["status"] == "Good"
    assert r["nodeId"] == "ns=2;i=2"
    assert isinstance(r["wert"], int)  # Int32, nicht Int64 (das wäre bei node-opcua ein Paar)
