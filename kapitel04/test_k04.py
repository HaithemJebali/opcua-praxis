import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_lesen, open62541_lesen, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"


def test_client():
    with python_prozess("server.py", cwd=HIER):
        rc, out, err = python_ausgabe("client.py", cwd=HIER)
    assert rc == 0, err
    for zeile in ["Rohwert: 3.1 Double",
                  "Status: UncertainSensorNotAccurate | gut: False | unsicher: True",
                  "SourceTimestamp: 2026-12-28T08:00:00+00:00",
                  "ValueRank: 1",
                  "Gewicht: Typ AnalogItemType | Bereich 0.0 bis 1000.0 | Einheit g (UnitId 4674125)",
                  "Sollgewicht jetzt: 330.0",
                  "Sollgewicht als Float: BadTypeMismatch",
                  "Sollgewicht als Text: BadTypeMismatch",
                  "Gewicht (nur lesbar): BadNotWritable"]:
        assert zeile in out, zeile


def test_unit_id_wie_in_der_spezifikation():
    sys.path.insert(0, HIER)
    from server import unit_id
    assert unit_id("KHZ") == 4933722 and unit_id("2N") == 12878  # Beispiele aus Teil 8


def test_gegenproben():
    with python_prozess("server.py", cwd=HIER):
        n = node_opcua_lesen(URL, "/2:Abfuellstation/2:Rohwert")
        c = open62541_lesen(URL, "2:Abfuellstation/2:LetzteGewichte")
        e = node_opcua_lesen(URL, "/2:Abfuellstation/2:Gewicht/0:EngineeringUnits")
        r = open62541_lesen(URL, "2:Abfuellstation/2:Gewicht/0:EURange")
    assert n["status"] == "UncertainSensorNotAccurate" and n["wert"] == 3.1
    assert c["array"] is True and "[498.7, 501.2, 499.9, 500.4, 502.0]" in c["wert"]
    assert e["wert"]["unitId"] == 4674125 and e["wert"]["displayName"]["text"] == "g"
    assert r["typ"] == "Range" and "High: 1000.0" in r["wert"]
