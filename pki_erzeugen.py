"""Zertifikate für die Kapitel 13 bis 17 erzeugen und verteilen.

Das Repository enthält keine Schlüssel. Dieses Skript erzeugt mit kapitel13/zertifikate.py
selbstsignierte Zertifikate für Server, Leitstand und einen fremden Client und legt Kopien dort ab,
wo die Beispiele sie erwarten. Die Zertifikate gelten ein Jahr; danach das Skript erneut ausführen.
"""
import shutil
import subprocess
import sys
from pathlib import Path

HIER = Path(__file__).parent
K13 = HIER / "kapitel13"

subprocess.run([sys.executable, "zertifikate.py"], cwd=K13, check=True)
pki = K13 / "pki"
for ordner, dateien in {K13 / "vertraut": ["leitstand.der"],
                        K13 / "server_vertraut": ["server.der"],
                        K13 / "anderer_server": ["fremd.der"]}.items():
    ordner.mkdir(exist_ok=True)
    for d in dateien:
        shutil.copy(pki / d, ordner / d)
ziel = HIER / "kapitel14" / "pki"
ziel.mkdir(exist_ok=True)
for d in pki.iterdir():
    shutil.copy(d, ziel / d.name)
print("Zertifikate erzeugt und verteilt.")
