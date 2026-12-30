"""Kapitel 12: Versuche zu den Übungen.

python3 versuch_uebungen.py lang          Übung 1: 20 s getrennt
python3 versuch_uebungen.py queue1        Übung 2: 3 s getrennt, Warteschlange 1
python3 versuch_uebungen.py historie      Übung 3: Server-Neustart, Lücke aus der Historie
python3 versuch_uebungen.py ohne          Übung 4: 3 s getrennt, auto_reconnect=False
"""
import os
import subprocess
import sys
import time

FALL = sys.argv[1]
py = sys.executable
HIER = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HIER, "zaehler.db")
if os.path.exists(DB):
    os.remove(DB)


def server_starten():
    if FALL == "historie":
        return subprocess.Popen([py, "server_historie.py", DB], cwd=HIER, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
    return subprocess.Popen([py, "../server.py"], cwd=HIER, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


dauer = {"lang": "35", "queue1": "16", "historie": "16", "ohne": "16"}[FALL]
args = {"lang": [], "queue1": ["--queue", "1"], "historie": ["--historie"], "ohne": ["--ohne-reconnect"]}[FALL]
server = server_starten()
proxy = subprocess.Popen([py, "../proxy.py", "4841", "4840"], cwd=HIER, stdin=subprocess.PIPE, text=True,
                         stdout=subprocess.DEVNULL)
time.sleep(3)
client = subprocess.Popen([py, "client_uebungen.py", "opc.tcp://localhost:4841/abfuellstation/", dauer, *args],
                          cwd=HIER, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
time.sleep(5)
if FALL == "historie":
    print("[Versuch] Server beendet", flush=True)
    server.terminate()
    server.wait()
    time.sleep(3)
    server = server_starten()
else:
    sekunden = 20 if FALL == "lang" else 3
    print(f"[Versuch] Netz für {sekunden} s getrennt", flush=True)
    proxy.stdin.write(f"trennen {sekunden}\n")
    proxy.stdin.flush()
print(client.communicate(timeout=90)[0], end="")
for p in (server, proxy):
    p.terminate()
    p.wait()
if os.path.exists(DB):
    os.remove(DB)
