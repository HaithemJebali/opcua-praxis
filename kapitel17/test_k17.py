"""Kapitel 17: Prüfungen gegen eine OpenPLC Runtime v4 mit dem hochgeladenen Projekt.

Vorbereitung (Kapitel 17): projekt/ im OpenPLC Editor öffnen, die Passwörter der Benutzer
bediener und engineer setzen, mit der Runtime verbinden und "Build and upload" ausführen.

  OPENPLC_URL       Endpunkt, etwa opc.tcp://192.0.2.10:4840/openplc/opcua (Pflicht)
  OPENPLC_PROFIL    "offen" (beide Profile eingeschaltet) oder "verschluesselt" (nur_lesen aus)
  BEDIENER_PASSWORT, ENGINEER_PASSWORT   die im Editor gesetzten Passwörter
  OPENPLC_LOG       optional: Protokolldatei der Runtime, um die DENY-Zeilen zu prüfen

Ohne OPENPLC_URL werden die Tests übersprungen.
"""
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_lesen, python_ausgabe  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = os.environ.get("OPENPLC_URL")
PROFIL = os.environ.get("OPENPLC_PROFIL", "offen")
BEDIENER = os.environ.get("BEDIENER_PASSWORT", "")
ENGINEER = os.environ.get("ENGINEER_PASSWORT", "")
LOG = os.environ.get("OPENPLC_LOG")

pytestmark = pytest.mark.skipif(not URL, reason="OPENPLC_URL nicht gesetzt")


def ausgabe(skript, *args):
    rc, out, err = python_ausgabe(skript, cwd=HIER, args=list(args), timeout=120)
    return out + "\n" + err


@pytest.mark.skipif(PROFIL != "offen", reason="nur mit beiden Profilen")
def test_bedienen_ueber_opcua():
    rc, out, err = python_ausgabe("client.py", cwd=HIER, args=[URL, BEDIENER], timeout=120)
    assert rc == 0, err
    assert "Datentypen: {'Cmd_Start': 'Boolean', 'Cmd_Stopp': 'Boolean', 'Q1_Band': 'Boolean', 'Stueck': 'Int16'}" in out
    assert "Anonym Cmd_Start schreiben: BadInternalError" in out
    assert "Nach Start: Q1_Band=True Stueck=1" in out
    assert "Nach zweitem Start: Q1_Band=True Stueck=2" in out
    assert "Bediener Stueck schreiben: BadInternalError" in out
    assert out.rstrip().endswith("Nach Stopp: Q1_Band=False Stueck=0")
    n = node_opcua_lesen(URL, "/2:Q1_Band")              # die Variablen hängen direkt unter Objects
    assert n["status"] == "Good" and n["wert"] is False
    assert "Endpunkt ohne Sicherheit, Bediener schreibt Cmd_Stopp: Good" in ausgabe("offen_mit_passwort.py", URL, BEDIENER)
    if LOG:
        log = open(LOG, errors="replace").read()
        assert "DENY write for user anonymous (role: viewer) on node Abfuellstation.Cmd_Start" in log


@pytest.mark.skipif(PROFIL != "verschluesselt", reason="nur mit ausgeschaltetem Profil nur_lesen")
def test_nur_verschluesselt():
    code = ("import asyncio, sys\nfrom asyncua import Client\n"
            "eps = asyncio.run(Client(sys.argv[1]).connect_and_get_server_endpoints())\n"
            "print(sorted((e.SecurityPolicyUri.rsplit('#')[-1], e.SecurityMode.name) for e in eps))")
    r = subprocess.run([sys.executable, "-c", code, URL], capture_output=True, text=True, timeout=60)
    assert r.stdout.strip() == "[('Basic256Sha256', 'SignAndEncrypt')]"
    assert "No matching endpoints" in ausgabe("offen_mit_passwort.py", URL, BEDIENER)
    out2 = ausgabe("loesungen/uebung2_engineer.py", URL, ENGINEER)
    assert "Engineer Stueck schreiben: BadInternalError" in out2 and "Eine Sekunde später: 0" in out2
    out3 = ausgabe("loesungen/uebung3_abo.py", URL, BEDIENER)
    zeilen = [z.strip() for z in out3.splitlines() if z.strip()]
    assert zeilen == ["Q1_Band = False", "Stueck = 0", "Cmd_Start gedrückt:", "Q1_Band = True", "Stueck = 1",
                      "Cmd_Start gedrückt:", "Stueck = 2", "Cmd_Stopp gedrückt:", "Q1_Band = False", "Stueck = 0"]
