import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_lesen, open62541_lesen, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"


def test_client():
    with python_prozess("server.py", cwd=HIER):
        rc, out, err = python_ausgabe("client.py", cwd=HIER)
    assert rc == 0, err
    assert "Station2: Typ AbfuellstationMitVerschliesserType" in out
    assert "Instanzen von AbfuellstationType (mit Untertypen): ['Station1', 'Station2', 'Station3']" in out
    assert "im Typ: Kommentar: Optional" in out
    st3 = out.split("Station3:")[1].split("Instanzen")[0]
    assert "Kommentar" not in st3 and "Laeuft" in st3
    assert "Hersteller = Muster GmbH" in out


def test_gegenproben():
    with python_prozess("server.py", cwd=HIER):
        d = node_opcua_lesen(URL, "/2:Linie1/2:Station2/2:Deckel")
        h = open62541_lesen(URL, "2:Linie1/2:Station1/2:Hersteller")
        b = open62541_lesen(URL, "2:Linie1/2:Station2/2:Band/2:Laeuft")
        with pytest.raises(RuntimeError):
            open62541_lesen(URL, "2:Linie1/2:Station3/2:Kommentar")
    assert d["status"] == "Good" and d["wert"] == 0
    assert h["wert"] == "'Muster GmbH'" and h["typ"] == "String"
    assert b["typ"] == "Boolean" and b["wert"] == "false"
