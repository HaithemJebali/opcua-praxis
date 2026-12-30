import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))


def test_erkunden():
    with python_prozess("server.py", cwd=HIER):
        rc, out, err = python_ausgabe("erkunden.py", cwd=HIER)
    assert rc == 0, err
    assert "2: http://example.org/abfuellstation" in out
    assert "    2:Gewicht  [Variable, ns=2;i=5]" in out
    assert "  2:Charge  [Variable, ns=2;s=Abfuellstation.Charge]" in out
    assert "<- Organizes            0:Objects" in out
    assert "-> HasTypeDefinition    0:BaseObjectType" in out
    assert "Charge über NodeId gelesen: C-0001" in out


def test_namensraum_und_schreibrecht():
    rc, out, err = python_ausgabe("probe.py", cwd=HIER)
    assert rc == 0, err
    assert "Index: 2" in out
    assert "W BadNotWritable" in out
    assert "W2 geschrieben 2.0" in out
    assert "ns=2;g=12345678-1234-5678-1234-567812345678" in out


def test_gegenprobe_string_nodeid():
    from laborhilfe import node_opcua_lesen
    with python_prozess("server.py", cwd=HIER):
        r = node_opcua_lesen("opc.tcp://localhost:4840/abfuellstation/", "/2:Abfuellstation/2:Charge")
    assert r == {"nodeId": "ns=2;s=Abfuellstation.Charge", "wert": "C-0001", "status": "Good"}
