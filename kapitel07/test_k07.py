import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_ereignisse, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"


def test_client():
    with python_prozess("server.py", cwd=HIER):
        rc, out, err = python_ausgabe("client.py", cwd=HIER)
    assert rc == 0, err
    assert "Felder: ['Gewicht', 'Flasche']" in out
    assert "Alle außerhalb der Toleranz: True" in out
    assert int(out.split("Empfangen: ")[-1].split()[0]) >= 1
    assert "Am Server-Objekt empfangen: 0" in out
    assert "SourceName: Abfuellstation" in out and "EventId: 32 Bytes" in out


def test_gegenprobe_node_opcua():
    with python_prozess("server.py", cwd=HIER):
        ereignisse = node_opcua_ereignisse(URL, "/2:Abfuellstation", 6,
                                           ["Message", "Severity", "SourceName", "2:Gewicht", "2:Flasche"])
    assert ereignisse
    for e in ereignisse:
        assert e["Severity"] == 500 and e["SourceName"] == "Abfuellstation"
        assert abs(e["2:Gewicht"] - 500.0) > 5.0
        assert e["Message"] == f"Flasche {e['2:Flasche']} aussortiert: {e['2:Gewicht']} g"
