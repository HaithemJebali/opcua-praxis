"""Kapitel 14, Übung 2: einen Eintrag in der Kontendatei anlegen oder ersetzen.

python3 konto_anlegen.py konten.json NAME ROLLE   (fragt nach dem Passwort)
python3 konto_anlegen.py konten.json NAME ROLLE --passwort-aus-umgebung   (liest KONTO_PASSWORT)
"""
import getpass
import json
import os
import sys

from benutzer_uebungen import konto

datei, name, rolle = sys.argv[1:4]
passwort = os.environ["KONTO_PASSWORT"] if "--passwort-aus-umgebung" in sys.argv else getpass.getpass()
konten = json.load(open(datei, encoding="utf-8")) if os.path.exists(datei) else []
konten = [k for k in konten if k["name"] != name] + [konto(name, passwort, rolle)]
with open(datei, "w", encoding="utf-8") as f:
    json.dump(konten, f, indent=2)
print(f"{name} ({rolle}) in {datei}, {len(konten)} Konten")
