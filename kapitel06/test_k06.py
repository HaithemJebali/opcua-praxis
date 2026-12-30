import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_aufruf, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"


def test_client():
    with python_prozess("server.py", cwd=HIER):
        rc, out, err = python_ausgabe("client.py", cwd=HIER)
    assert rc == 0, err
    for zeile in ["Starten: ok, Ergebnis []",
                  "Starten (zweites Mal): BadInvalidState",
                  "Details: ('BadInvalidArgument', ['BadOutOfRange', 'Good'])",
                  "AuftragLaden(330): BadArgumentsMissing",
                  "Details: ('BadInvalidArgument', ['BadTypeMismatch', 'Good'])",
                  "AuftragLaden(330, 100) mit Python-Zahlen: ok, Ergebnis [200]",
                  "Sollgewicht = 330.0", "Auftrag = 100"]:
        assert zeile in out, zeile


def test_gegenprobe_node_opcua():
    d, i = {"typ": "Double", "wert": 250}, {"typ": "Int32", "wert": 10}
    with python_prozess("server.py", cwd=HIER):
        ok = node_opcua_aufruf(URL, "/2:Abfuellstation", "2:AuftragLaden", [d, i])
        bereich = node_opcua_aufruf(URL, "/2:Abfuellstation", "2:AuftragLaden", [d, {"typ": "Int32", "wert": 0}])
        text = node_opcua_aufruf(URL, "/2:Abfuellstation", "2:AuftragLaden", [{"typ": "String", "wert": "250"}, i])
        start1 = node_opcua_aufruf(URL, "/2:Abfuellstation", "2:Starten", [])
        start2 = node_opcua_aufruf(URL, "/2:Abfuellstation", "2:Starten", [])
    assert ok["status"] == "Good" and ok["ausgaenge"] == [{"typ": "UInt32", "wert": 20}]
    assert bereich["status"] == "BadInvalidArgument" and bereich["eingaenge"] == ["Good", "BadOutOfRange"]
    assert text["eingaenge"] == ["BadTypeMismatch", "Good"] and text["ausgaenge"] == []
    assert start1["status"] == "Good" and start2["status"] == "BadInvalidState"
