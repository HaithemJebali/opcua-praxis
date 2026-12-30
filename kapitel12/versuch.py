"""Kapitel 12: Netzausfall und Neustart nachstellen.

python3 versuch.py netz      Verbindung für 3 s trennen
python3 versuch.py neustart  Server beenden und nach 3 s neu starten
"""
import subprocess
import sys
import time

FALL = sys.argv[1]
py = sys.executable


def warte(sekunden):
    time.sleep(sekunden)


server = subprocess.Popen([py, "server.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
proxy = subprocess.Popen([py, "proxy.py", "4841", "4840"], stdin=subprocess.PIPE, text=True,
                         stdout=subprocess.DEVNULL)
warte(3)
client = subprocess.Popen([py, "client.py", "opc.tcp://localhost:4841/abfuellstation/", "16"],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
warte(5)
print(f"[Versuch] {'Netz getrennt' if FALL == 'netz' else 'Server beendet'}", flush=True)
if FALL == "netz":
    proxy.stdin.write("trennen 3\n")
    proxy.stdin.flush()
else:
    server.terminate()
    server.wait()
    warte(3)
    server = subprocess.Popen([py, "server.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(client.communicate(timeout=60)[0], end="")
for p in (server, proxy):
    p.terminate()
    p.wait()
