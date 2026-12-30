"""Lösungen aus Anhang A: jede Lösung läuft und liefert die Zeilen aus dem Buch.

Läuft wie die Kapiteltests mit pytest; Kapitel 17 prüft kapitel17/test_k17.py.
Die Tests zu Kapitel 7 und 11 dauern je etwa eine Minute.
"""
import os
import re
import subprocess
import sys
import time

from laborhilfe import node_opcua_ereignisse, open62541_lesen, python_ausgabe, python_prozess

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840/abfuellstation/"


def ordner(kap):
    """"k07" -> kapitel07/loesungen"""
    return os.path.join(HIER, "kapitel" + kap[1:], "loesungen")


def aus(kap, skript, *args, timeout=120):
    rc, out, err = python_ausgabe(skript, cwd=ordner(kap), args=list(args), timeout=timeout)
    return out + err


def test_k02():
    with python_prozess("server_gewicht.py", cwd=ordner("k02")):
        assert "Gewicht: 0.0 Typ: Double" in aus("k02", "client_gewicht.py")
        assert "None_ ['Anonymous', 'Certificate', 'UserName']" in aus("k02", "endpunkte.py")
    with python_prozess("server_gewicht.py", port=4841, cwd=ordner("k02"), args=["4841"]):
        assert "Typ: Double" in aus("k02", "client_gewicht.py", "4841")
    r = subprocess.run([sys.executable, "server_ohne_typ.py"], cwd=ordner("k02"), capture_output=True, text=True,
                       timeout=20)
    assert "BadTypeMismatch" in r.stdout + r.stderr


def test_k03():
    with python_prozess("server_varianten.py", cwd=ordner("k03")):
        assert "0:GetMonitoredItems  [Method, i=11492]" in aus("k03", "baum_server.py")
    with python_prozess("server_varianten.py", cwd=ordner("k03"), args=["--string-ids"]):
        assert "2:Gewicht  [Variable, ns=2;s=Abfuellstation.Waage.Gewicht]" in aus("k03", "baum_station.py")
    with python_prozess("server_varianten.py", cwd=ordner("k03"), args=["--zweiter-ns"]):
        out = aus("k03", "client_ns.py")
        assert "Mit fester 2: BadNoMatch" in out and "Index 3: Stueck = 0" in out
    with python_prozess("server_varianten.py", cwd=ordner("k03"), args=["--schreibbar"]):
        out = aus("k03", "schreiben.py")
        assert "Charge jetzt: C-0002" in out and "Gewicht schreiben: BadNotWritable" in out


def test_k04():
    with python_prozess("server_uebungen.py", cwd=ordner("k04")):
        out = aus("k04", "client_uebungen.py")
        assert "(UnitId 4933453)" in out and "Status: BadSensorFailure" in out
        assert "Ohne raise_on_bad_status=False: BadSensorFailure" in out
        out = aus("k04", "sollwert.py", "330,5", "viel")
        assert "Sollgewicht ist jetzt 330.5 g" in out and "Bitte eine Zahl" in out and "nicht geändert" in out


def test_k05():
    with python_prozess("server_uebungen.py", cwd=ordner("k05")):
        out = aus("k05", "client_uebungen.py")
        assert "Station3: Sollgewicht 480.0 (geschrieben), kein Kommentar" in out
        assert "['Station1', 'Station2', 'Station3', 'Station4']" in out and "Summe Stueck: 100" in out


def test_k06():
    with python_prozess("server_uebungen.py", cwd=ordner("k06")):
        out = aus("k06", "client_uebungen.py")
    for zeile in ("während Lauf: BadInvalidState", "drei Argumenten: BadTooManyArguments",
                  "ZaehlerZuruecksetzen (nochmal): ok, Ergebnis [0]",
                  "Meldung für ('330', 100): Sollgewicht: falscher Datentyp",
                  "Meldung für (330.0, 10): Auftrag angenommen"):
        assert zeile in out


def test_k07():
    with python_prozess("server_uebungen.py", cwd=ordner("k07")):
        out = aus("k07", "client_uebungen.py", "60", timeout=150)
        felder = node_opcua_ereignisse(URL, "/2:Abfuellstation", 4, ["Time", "2:Gewicht"])
    assert "lückenlos: True" in out and "Bereiche: ['hoch', 'niedrig']" in out
    gemeldet = int(re.search(r"(\d+) aussortiert gemeldet", out).group(1))
    assert f"Summe der Zähler aus AuftragFertig: {gemeldet}" in out
    assert felder and set(felder[0]) == {"Time", "2:Gewicht"}


def test_k08():
    with python_prozess("server_uebungen.py", cwd=ordner("k08")):
        out = aus("k08", "client_uebungen.py", "--sieben")
        roh = open62541_lesen(URL, "2:Abfuellstation/2:Rezept")
    assert "Code=4711" in out and "-> unbekannter Wert" in out
    assert "UaBody: '\x02\x00\x00\x00" in roh["wert"]
    aus("k08", "server_uebungen.py", "--export")
    pruefung = subprocess.run([sys.executable, "../nodeset_pruefen.py", "modell_komplett.xml",
                               os.path.join(HIER, "kapitel08", "schema", "UANodeSet.xsd"), "--reparieren"],
                              cwd=ordner("k08"), capture_output=True, text=True)
    assert "gültig" in pruefung.stdout
    with python_prozess("server_import_komplett.py", cwd=ordner("k08")):
        assert "Charge='C-0815'" in aus("k08", "client_uebungen.py")


def test_k09():
    with python_prozess("server_uebungen.py", cwd=ordner("k09"), args=["--unvollstaendig"]):
        time.sleep(2)
        out = aus("k09", "client_uebungen.py")
    assert "YearOfConstruction: 2026 (UInt16)" in out and "AF-2026-0043" in out
    assert "Prüfung: ['SerialNumber leer']" in out and out.count("Prüfung: vollständig") == 2


def test_k10():
    with python_prozess("../server.py", cwd=ordner("k10")):
        out = aus("k10", "client_uebungen.py")
    assert "Lücken: []" in out and "async for: 20 Werte" in out
    assert re.search(r"Totband 0,5 g: Sprünge \[.*0\.6", out)


def test_k11():
    db = os.path.join(ordner("k11"), "test.db")
    if os.path.exists(db):
        os.remove(db)
    with python_prozess("server_uebungen.py", cwd=ordner("k11"), args=[db, "--zaehler-lang"]):
        time.sleep(62)
        out = aus("k11", "client_uebungen.py", "60")
    os.remove(db)
    assert re.search(r"Quote 3[23]\.\d %", out) and "min 490.0 g, max 504.0 g" in out
    out = aus("k11", "neustart.py")
    m = re.findall(r"vor dem Neustart (\d+) Werte, nach dem Neustart (\d+) Werte", out)
    assert int(m[0][1]) > int(m[0][0]) and m[1][0] == m[1][1]


def test_k12():
    out = aus("k12", "versuch_uebungen.py", "lang")
    assert "(session reused)" in out and "Unstetigkeiten: []" in out
    out = aus("k12", "versuch_uebungen.py", "queue1")
    assert "(26, 31)" in out or re.search(r"\((\d+), (\d+)\)", out)
    out = aus("k12", "versuch_uebungen.py", "historie")
    assert "aus der Historie nachgelesen" in out and re.search(r"Unstetigkeiten: \[\(\d+, 0\)\]", out)
    out = aus("k12", "versuch_uebungen.py", "ohne")
    assert "BadShutdown" in out and "Reconnected" not in out


def test_k13():
    with python_prozess("server_uebungen.py", cwd=ordner("k13"), args=["--aes128"]):
        out = aus("k13", "client_uebungen.py", "aes128")
    assert "Aes128_Sha256_RsaOaep  SignAndEncrypt  Stufe 75" in out and "aes128: verbunden" in out
    with python_prozess("server_uebungen.py", cwd=ordner("k13"), args=["--pruefen"]):
        assert "falscher-uri: BadCertificateUriInvalid" in aus("k13", "client_uebungen.py", "falscher-uri")
    with python_prozess("server_uebungen.py", cwd=ordner("k13"), args=["--offen"]):
        assert "Aes256 SignAndEncrypt: gelesen C-4711-GEHEIM" in aus("k13", "mitschnitt_aes256.py")
    subprocess.run(["sh", "ca_erzeugen.sh"], cwd=ordner("k13"), check=True, capture_output=True)
    with python_prozess("server_uebungen.py", cwd=ordner("k13"), args=["--pruefen", "--vertraut=vertraut_ca"]):
        assert "ca: verbunden" in aus("k13", "client_uebungen.py", "ca")


def test_k14():
    konten = os.path.join(ordner("k14"), "konten.json")
    if os.path.exists(konten):
        os.remove(konten)
    for name, rolle, pw in (("pruefer", "qualitaet", "qs-2026"), ("bediener", "bediener", "abfuellen-2026"),
                            ("admin", "admin", "sehr-geheim-2026")):
        subprocess.run([sys.executable, "konto_anlegen.py", "konten.json", name, rolle, "--passwort-aus-umgebung"],
                       cwd=ordner("k14"), env=dict(os.environ, KONTO_PASSWORT=pw), check=True, capture_output=True)
    with python_prozess("server_uebungen.py", cwd=ordner("k14")):
        out = aus("k14", "client_uebungen.py")
    assert ("qualitaet: lesen ok | Historie ok | schreiben BadUserAccessDenied | Starten BadUserAccessDenied"
            " | Subscription BadUserAccessDenied") in out
    assert "bediener: Starten ok | Stoppen BadUserAccessDenied" in out
    assert "in einer Anfrage BadUserAccessDenied" in out and "Sollgewicht danach 480.0" in out


def test_k15():
    with python_prozess("publisher_uebungen.py", cwd=ordner("k15"), args=["--intervall", "100"]):
        out = aus("k15", "mitlesen_folge.py", "5")
    assert 45 <= int(re.search(r"(\d+) Nachrichten", out).group(1)) <= 52 and "Lücken: []" in out
    with python_prozess("publisher_uebungen.py", cwd=ordner("k15"), args=["--zwei-writer"]):
        out = aus("k15", "subscriber_zwei.py")
        r = subprocess.run(["./pubsub_empfang_writer2", "opc.udp://239.0.0.1:4850", "3"], cwd=ordner("k15"),
                           capture_output=True, text=True, timeout=30)
    paare = [tuple(map(float, p)) for p in re.findall(r"\((\d+), ([\d.]+)\)", out)]
    assert paare and all(s == 500.0 + n % 3 for n, s in paare)
    assert [z for z in r.stdout.splitlines() if z.startswith("{")] == ['{"stueck": 0, "gewicht": 0.0, "laeuft": false}']


def test_k16():
    d = ordner("k16")
    subprocess.run(["make", "-s"], cwd=d, check=True)
    def server(*args):
        p = subprocess.Popen(["./server_uebungen", *args], cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
        return p
    p = server()
    try:
        c = subprocess.run(["./client_uebungen"], cwd=d, capture_output=True, text=True, timeout=30).stdout
        out = aus("k16", "client_python_uebungen.py")
    finally:
        p.terminate(); p.wait()
    assert "in den 2 s danach 0 Meldungen" in c and "write_value(250.0): BadWriteNotSupported" in out
    p = server("--zeitstempel")
    try:
        assert "write_value(250.0): Good" in aus("k16", "client_python_uebungen.py")
    finally:
        p.terminate(); p.wait()
    p = server("--sicher", "../../kapitel13/pki")
    try:
        assert "verbunden mit Basic256Sha256" in aus("k16", "client_python_uebungen.py", "--sicher")
    finally:
        p.terminate(); p.wait()
