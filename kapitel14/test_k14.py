import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_benutzer, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"
SOLL = "ns=2;s=Abfuellstation.Sollgewicht"


def test_rollen():
    with python_prozess("server.py", cwd=HIER):
        rc, out, err = python_ausgabe("client.py", cwd=HIER, timeout=120)
        ok = node_opcua_benutzer(URL, "bediener", "abfuellen-2026", SOLL, 340)
        nein = node_opcua_benutzer(URL, "beobachter", "nur-schauen", SOLL, 340)
        falsch = node_opcua_benutzer(URL, "bediener", "falsch", SOLL, 340)
    assert rc == 0, err
    zeilen = out.splitlines()
    assert zeilen[0].split() == ["anonym", "Anmeldung:", "BadIdentityTokenRejected"]
    assert zeilen[1].split() == ["bediener", "Anmeldung:", "BadUserAccessDenied"]
    assert zeilen[2] == ("beobachter  lesen ok | Sollgewicht BadUserAccessDenied | Stueck BadUserAccessDenied"
                         " | Starten BadUserAccessDenied | Knoten anlegen BadUserAccessDenied")
    assert zeilen[3] == ("bediener    lesen ok | Sollgewicht ok | Stueck BadUserAccessDenied"
                         " | Starten ok | Knoten anlegen BadUserAccessDenied")
    assert zeilen[4] == "admin       lesen ok | Sollgewicht ok | Stueck ok | Starten ok | Knoten anlegen ok"
    assert ok == {"anmeldung": "ok", "schreiben": "Good"}
    assert "BadUserAccessDenied" in nein["fehler"]
    assert falsch["anmeldung"] == "abgelehnt" and "BadUserAccessDenied" in falsch["fehler"]
