import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))


def versuch(fall):
    r = subprocess.run([sys.executable, "versuch.py", fall], cwd=HIER, capture_output=True, text=True, timeout=120)
    return r.stdout


def test_netzausfall_ohne_verlust():
    out = versuch("netz")
    assert "Verbindung verloren: ConnectionError" in out
    assert "Reconnected successfully (session reused)" in out
    assert "Unstetigkeiten: []" in out
    assert int(re.search(r"nachgeholt (\d+)", out).group(1)) > 0
    anzahl = int(re.search(r"(\d+) Werte, von", out).group(1))
    assert 150 <= anzahl <= 165                      # 16 s mit 10 Werten je Sekunde, nichts verloren


def test_neustart_neue_sitzung():
    out = versuch("neustart")
    assert "Reconnected successfully (session recreated)" in out
    sprung = re.search(r"Unstetigkeiten: \[\((\d+), (\d+)\)\]", out)
    assert sprung and int(sprung.group(2)) < int(sprung.group(1))    # Zähler beginnt neu
    assert "nachgeholt 0" in out
