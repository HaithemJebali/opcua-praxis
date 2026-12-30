import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import HIER as LABOR, node_opcua_sicher, python_ausgabe, python_prozess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"
PFAD = "/2:Abfuellstation/2:Charge"


def test_ohne_pruefung_jeder_client():
    with python_prozess("server.py", cwd=HIER):
        rc, leit, _ = python_ausgabe("client.py", cwd=HIER, args=["leitstand"])
        rc2, fremd, _ = python_ausgabe("client.py", cwd=HIER, args=["fremd"])
    assert "Basic256Sha256         SignAndEncrypt  Stufe  70" in leit
    assert "Aes256_Sha256_RsaPss   SignAndEncrypt  Stufe  80" in leit
    assert "Ohne Sicherheit: BadSecurityPolicyRejected" in leit
    assert "Basic256Sha256 als leitstand: verbunden, Charge = C-4711-GEHEIM" in leit
    assert "Mit Serverprüfung (server_vertraut/): verbunden" in leit
    assert "Mit Serverprüfung (anderer_server/): BadCertificateUntrusted" in leit
    assert "Basic256Sha256 als fremd: verbunden" in fremd           # asyncua prüft ohne Validator nicht


def test_mit_pruefung(tmp_path):
    shutil.copy(os.path.join(HIER, "vertraut", "leitstand.der"), tmp_path)
    args = ["--pruefen", f"--vertraut={tmp_path}"]
    with python_prozess("server.py", cwd=HIER, args=args):
        _, leit, _ = python_ausgabe("client.py", cwd=HIER, args=["leitstand"])
        _, fremd, _ = python_ausgabe("client.py", cwd=HIER, args=["fremd"])
        n = node_opcua_sicher(URL, PFAD)
    assert "Basic256Sha256 als leitstand: verbunden" in leit
    assert "Basic256Sha256 als fremd: BadCertificateUntrusted" in fremd
    assert n["ergebnis"] == "abgelehnt" and "BadCertificateUntrusted" in n["fehler"]
    # Zertifikat von node-opcua vertrauen
    shutil.copy(os.path.join(LABOR, "gegenprobe", "pki-node", "own", "certs", "client_certificate.pem"),
                tmp_path / "gegenprobe.pem")
    with python_prozess("server.py", cwd=HIER, args=args):
        n = node_opcua_sicher(URL, PFAD)
    assert n == {"ergebnis": "verbunden", "wert": "C-4711-GEHEIM"}


def test_mitschnitt():
    with python_prozess("server.py", cwd=HIER, args=["--offen"]):
        r = subprocess.run([sys.executable, "mitschnitt.py"], cwd=HIER, capture_output=True, text=True, timeout=120)
    assert "Ohne Sicherheit: gelesen C-4711-GEHEIM" in r.stdout and "Klartext gefunden: True" in r.stdout
    zeilen = dict(z.split(":", 1) for z in r.stdout.splitlines())
    assert zeilen["SignAndEncrypt"].endswith("Klartext gefunden: False")
    assert zeilen["Sign"].endswith("Klartext gefunden: True")
