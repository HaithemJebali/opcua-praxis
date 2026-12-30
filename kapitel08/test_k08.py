import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_lesen, open62541_lesen, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"
XSD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema", "UANodeSet.xsd")


def test_struktur_lesen_und_schreiben():
    with python_prozess("server.py", cwd=HIER):
        vorher = open62541_lesen(URL, "2:Abfuellstation/2:Rezept")
        rc, out, err = python_ausgabe("client.py", cwd=HIER)
        n = node_opcua_lesen(URL, "/2:Abfuellstation/2:Rezept")
    assert rc == 0, err
    assert "Ohne Definitionen: ExtensionObject" in out
    assert "Geladene Typen: ['Betriebsart', 'Rezept']" in out
    assert "Bemerkung='Sommeraktion'" in out and "Betriebsart jetzt: Automatik" in out
    assert vorher["typ"] == "ExtensionObject" and "UaBody" in vorher["wert"]       # open62541 kennt den Typ nicht
    assert n["wert"] == {"name": "Apfelsaft 0,33 l", "sollgewicht": 330, "toleranz": 5,
                         "betriebsart": 2, "bemerkung": "Sommeraktion"}


def test_nodeset_export_pruefen_import(tmp_path):
    for f in ("server.py", "modell.py", "server_import.py", "client.py", "nodeset_pruefen.py"):
        shutil.copy(os.path.join(HIER, f), tmp_path)
    r = subprocess.run([sys.executable, "server.py", "--export"], cwd=tmp_path, capture_output=True, text=True)
    assert "exportiert: ['Betriebsart', 'Rezept', 'Default Binary']" in r.stdout
    p1 = subprocess.run([sys.executable, "nodeset_pruefen.py", "abfuellstation.xml", XSD], cwd=tmp_path,
                        capture_output=True, text=True)
    assert p1.returncode == 1 and "IsOptional" in p1.stdout
    p2 = subprocess.run([sys.executable, "nodeset_pruefen.py", "abfuellstation.xml", XSD, "--reparieren"],
                        cwd=tmp_path, capture_output=True, text=True)
    assert p2.returncode == 0 and "gültig" in p2.stdout
    with python_prozess("server_import.py", cwd=str(tmp_path)):
        rc, out, err = python_ausgabe("client.py", cwd=str(tmp_path))
        n = node_opcua_lesen(URL, "/2:Abfuellstation/2:Rezept")
    assert rc == 0, err
    assert "Mit Definitionen: Rezept(Name='Orangensaft 1 l'" in out
    assert n["wert"]["name"] == "Apfelsaft 0,33 l"
