import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_lesen, open62541_lesen, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"
PFAD = "4:Machines/5:Abfuellstation/2:Identification/2:"


def test_client_und_gegenproben():
    with python_prozess("server.py", cwd=HIER):
        rc, out, err = python_ausgabe("client.py", cwd=HIER)
        seriennummer = node_opcua_lesen(URL, "/" + PFAD + "SerialNumber")
        hersteller = open62541_lesen(URL, PFAD + "Manufacturer")
    assert rc == 0, err
    assert "4: http://opcfoundation.org/UA/Machinery/" in out
    assert "Einstieg: 4:Machines" in out and "Maschine: Abfuellstation" in out
    assert "Identification vom Typ MachineIdentificationType" in out
    for zeile in ["2:Manufacturer: Muster Abfülltechnik GmbH", "2:SerialNumber: AF-2026-0042",
                  "2:ProductInstanceUri: urn:muster-abfuelltechnik.example:af500:AF-2026-0042"]:
        assert zeile in out
    assert seriennummer["wert"] == "AF-2026-0042" and seriennummer["nodeId"].startswith("ns=5;")
    assert hersteller["typ"] == "LocalizedText" and "Muster Abfülltechnik GmbH" in hersteller["wert"]
