"""Hilfsfunktionen für die Tests: Prozesse starten und auf einen Port warten."""
import contextlib
import json
import os
import socket
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
GEGENPROBE = os.path.join(HIER, "gegenprobe")


def warte_auf_port(port, host="127.0.0.1", timeout=20.0):
    ende = time.time() + timeout
    while time.time() < ende:
        with socket.socket() as s:
            if s.connect_ex((host, port)) == 0:
                return
        time.sleep(0.2)
    raise TimeoutError(f"Port {port} nicht erreichbar")


@contextlib.contextmanager
def python_prozess(skript, port=4840, cwd=None, args=()):
    """Startet ein Python-Skript im Hintergrund und wartet, bis es auf dem Port lauscht."""
    p = subprocess.Popen([sys.executable, skript, *args], cwd=cwd, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    try:
        warte_auf_port(port)
        yield p
    finally:
        p.terminate()
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            p.kill()


def python_ausgabe(skript, cwd=None, timeout=60, args=()):
    r = subprocess.run([sys.executable, skript, *args], cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def node_opcua_lesen(url, pfad):
    """Gegenprobe mit node-opcua: liest den Wert unter einem BrowsePath, Ergebnis als dict."""
    import json
    r = subprocess.run(["node", os.path.join(GEGENPROBE, "lese.js"), url, pfad],
                       capture_output=True, text=True, timeout=60)
    zeilen = [z for z in r.stdout.splitlines() if z.startswith("{")]
    if r.returncode != 0 or not zeilen:
        raise RuntimeError(r.stdout + r.stderr)
    return json.loads(zeilen[-1])


def open62541_lesen(url, pfad):
    """Gegenprobe mit open62541 (C): Pfad wie "2:Abfuellstation/2:Stueck", Ergebnis als dict."""
    import json
    r = subprocess.run([os.path.join(HIER, "c", "lese"), url, pfad], capture_output=True, text=True, timeout=60)
    zeilen = [z for z in r.stdout.splitlines() if z.startswith("{")]
    if r.returncode != 0 or not zeilen:
        raise RuntimeError(r.stdout + r.stderr)
    return json.loads(zeilen[-1])


def node_opcua_aufruf(url, objekt_pfad, methode, argumente):
    """Methode mit node-opcua aufrufen; argumente: Liste von {"typ": ..., "wert": ...}."""
    r = subprocess.run(["node", os.path.join(HIER, "gegenprobe", "aufruf.js"), url, objekt_pfad, methode,
                        json.dumps(argumente)], capture_output=True, text=True, timeout=60)
    zeilen = [z for z in r.stdout.splitlines() if z.startswith("{")]
    if r.returncode != 0 or not zeilen:
        raise RuntimeError(r.stdout + r.stderr)
    return json.loads(zeilen[-1])


def node_opcua_ereignisse(url, objekt_pfad, sekunden, felder):
    """Ereignisse mit node-opcua abonnieren; liefert eine Liste von dicts."""
    r = subprocess.run(["node", os.path.join(HIER, "gegenprobe", "ereignisse.js"), url, objekt_pfad, str(sekunden),
                        *felder], capture_output=True, text=True, timeout=60 + sekunden)
    if r.returncode != 0:
        raise RuntimeError(r.stdout + r.stderr)
    return [json.loads(z) for z in r.stdout.splitlines() if z.startswith("{")]


def node_opcua_abo(url, pfad, sekunden, abtastung_ms, totband=None):
    """Datenänderungen mit node-opcua zählen (Meldeintervall 500 ms, Warteschlange 1)."""
    args = ["node", os.path.join(HIER, "gegenprobe", "abo.js"), url, pfad, str(sekunden), str(abtastung_ms)]
    if totband is not None:
        args.append(str(totband))
    r = subprocess.run(args, capture_output=True, text=True, timeout=60 + sekunden)
    zeilen = [z for z in r.stdout.splitlines() if z.startswith("{")]
    if r.returncode != 0 or not zeilen:
        raise RuntimeError(r.stdout + r.stderr)
    return json.loads(zeilen[-1])


def node_opcua_historie(url, pfad, sekunden):
    """Rohwerte der letzten `sekunden` Sekunden mit node-opcua lesen."""
    r = subprocess.run(["node", os.path.join(HIER, "gegenprobe", "historie.js"), url, pfad, str(sekunden)],
                       capture_output=True, text=True, timeout=60)
    zeilen = [z for z in r.stdout.splitlines() if z.startswith("{")]
    if r.returncode != 0 or not zeilen:
        raise RuntimeError(r.stdout + r.stderr)
    return json.loads(zeilen[-1])


def node_opcua_sicher(url, pfad):
    """Mit node-opcua über Basic256Sha256/SignAndEncrypt lesen."""
    r = subprocess.run(["node", os.path.join(HIER, "gegenprobe", "sicher.js"), url, pfad],
                       capture_output=True, text=True, timeout=120)
    zeilen = [z for z in r.stdout.splitlines() if z.startswith("{")]
    if not zeilen:
        raise RuntimeError(r.stdout + r.stderr)
    return json.loads(zeilen[-1])


def node_opcua_benutzer(url, benutzer, passwort, nodeid, wert):
    """Mit node-opcua als Benutzer anmelden und einen Double schreiben."""
    r = subprocess.run(["node", os.path.join(HIER, "gegenprobe", "benutzer.js"), url, benutzer, passwort,
                        nodeid, str(wert)], capture_output=True, text=True, timeout=120)
    zeilen = [z for z in r.stdout.splitlines() if z.startswith("{")]
    if not zeilen:
        raise RuntimeError(r.stdout + r.stderr)
    return json.loads(zeilen[-1])
