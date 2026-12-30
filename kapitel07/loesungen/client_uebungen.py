"""Kapitel 7, Übungen 1, 2 und 4: beide Ereignistypen abonnieren und prüfen.

Aufruf: python3 client_uebungen.py [Sekunden]   (Voreinstellung 60)
"""
import asyncio
import random
import sys

from asyncua import Client

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


def bereich(severity):
    return "niedrig" if severity <= 333 else "mittel" if severity <= 666 else "hoch"


class Sammler:
    def __init__(self):
        self.ereignisse = []

    def event_notification(self, event):
        self.ereignisse.append(event)


def erwartet(von, bis):
    """Flaschen in (von, bis], die außerhalb der Toleranz liegen – aus denselben Zufallszahlen wie der Server."""
    rnd = random.Random(7)
    treffer = []
    for flasche in range(1, bis + 1):
        gewicht = round(rnd.gauss(500.0, 5.0), 1)
        if flasche > von and abs(gewicht - 500.0) > 5.0:
            treffer.append(flasche)
    return treffer


async def main(sekunden):
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        typen = [await client.nodes.base_event_type.get_child_from_string(f"{ns}:{n}")
                 for n in ("FlascheAussortiertEventType", "AuftragFertigEventType")]
        sammler = Sammler()
        abo = await client.create_subscription(100, sammler)
        await abo.subscribe_events(station.nodeid, [t.nodeid for t in typen])
        await asyncio.sleep(sekunden)
        await abo.delete()

    fertig = [e for e in sammler.ereignisse if e.EventType == typen[1].nodeid]
    aussortiert = [e for e in sammler.ereignisse if e.EventType == typen[0].nodeid]
    print("Auftrag fertig:", [(e.Anzahl, e.Aussortiert) for e in fertig])
    for e in aussortiert[:4]:
        print(f"  {e.Message.Text} | Severity {e.Severity} = {bereich(e.Severity)}")
    print("Bereiche:", sorted({bereich(e.Severity) for e in aussortiert}))
    von, bis = fertig[0].Anzahl, fertig[-1].Anzahl
    gesehen = [e.Flasche for e in aussortiert if von < e.Flasche <= bis]
    print(f"Flaschen {von + 1} bis {bis}: {len(gesehen)} aussortiert gemeldet, lückenlos: {gesehen == erwartet(von, bis)}")
    print("Summe der Zähler aus AuftragFertig:", sum(e.Aussortiert for e in fertig[1:]))


asyncio.run(main(float(sys.argv[1]) if len(sys.argv) > 1 else 60))
