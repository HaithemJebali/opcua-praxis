# opcua-praxis

Begleit-Repository zum Buch **OPC UA in der Praxis – Maschinen anbinden mit Python** von Haithem Jebali.

Jeder Ordner `kapitelNN` enthält die Programme eines Kapitels und einen Test, der sie startet und ihre Ausgaben mit dem Buch vergleicht. Im Unterordner `loesungen` stehen die Lösungen der Übungen aus Anhang A; `test_loesungen.py` prüft sie.

## Voraussetzungen

- Python 3.11 oder neuer (im Labor: 3.13)
- asyncua 3.0.1, lxml und pytest: `pip install -r requirements.txt`
- für die Gegenproben mit node-opcua: Node.js (im Labor: 22) und `npm install` im Ordner `gegenprobe`
- für die Gegenproben und Kapitel 15 und 16 in C: CMake, ein C-Compiler und die Entwicklerdateien von OpenSSL (unter Debian und Ubuntu `libssl-dev`); `c/bauen.sh` holt und baut open62541 1.5.11
- für Kapitel 17: OpenPLC Editor und OpenPLC Runtime v4

Die Beispiele benutzen die Ports 4840 bis 4842 auf dem eigenen Rechner und für PubSub die Multicast-Gruppe 239.0.0.1, Port 4850.

## Einrichten

```
pip install -r requirements.txt
(cd gegenprobe && npm install)
c/bauen.sh
python3 pki_erzeugen.py
```

`pki_erzeugen.py` erzeugt die selbstsignierten Zertifikate für die Kapitel 13 bis 17. Das Repository enthält bewusst keine privaten Schlüssel.

## Tests

```
python3 -m pytest kapitel02 kapitel03 …       # einzelne Kapitel
python3 -m pytest                             # alles, etwa 15 Minuten
```

Die Tests laufen nacheinander, weil fast alle Server Port 4840 benutzen. Läuft auf dem Rechner schon ein anderer OPC-UA-Server auf diesem Port, etwa die OpenPLC Runtime, schlagen sie fehl.

Kapitel 17 braucht eine laufende OpenPLC Runtime mit dem hochgeladenen Projekt aus `kapitel17/projekt`. Die Passwörter in der Projektdatei sind Platzhalter: Setzen Sie im Editor unter *Users* eigene, laden Sie das Projekt hoch und rufen Sie den Test so auf:

```
OPENPLC_URL=opc.tcp://<Adresse der Runtime>:4840/openplc/opcua \
BEDIENER_PASSWORT=… ENGINEER_PASSWORT=… OPENPLC_PROFIL=offen \
python3 -m pytest kapitel17
```

Nach dem Ausschalten des Profils *nur_lesen* und erneutem Hochladen dasselbe mit `OPENPLC_PROFIL=verschluesselt`. Ohne `OPENPLC_URL` überspringt pytest diese Tests.

## Fremde Dateien

- `kapitel09/nodesets/`: NodeSets DI, IA und OPC UA for Machinery aus dem Repository UA-Nodeset der OPC Foundation, MIT-Lizenz (`kapitel09/nodesets/LICENSE.md`).
- `kapitel08/schema/UANodeSet.xsd`: Schema der OPC Foundation aus demselben Repository, MIT-Lizenz (`kapitel08/schema/LICENSE.md`).

## Lizenz

MIT, siehe `LICENSE`.
