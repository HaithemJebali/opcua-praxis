import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import python_ausgabe  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))


def test_vergleich():
    rc, out, err = python_ausgabe("vergleich.py", cwd=HIER)
    assert rc == 0, err
    for zeile in ("NodeId:       ns=2;i=2", "BrowseName:   2:Gewicht",
                  "Beschreibung: Gewicht der Flasche auf der Waage in Gramm", "Datentyp:     Double",
                  "Wert:         498.7", "Status:       Good", "Zeitstempel:  vorhanden"):
        assert zeile in out
