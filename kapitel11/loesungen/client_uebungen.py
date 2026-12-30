"""Kapitel 11, Übungen 1, 2 und 4.

Aufruf: python3 client_uebungen.py [Sekunden für Übung 2, Voreinstellung 60]
"""
import asyncio
import sys
from datetime import UTC, datetime, timedelta

from asyncua import Client

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


def ruecksprunge(werte):
    """Übung 4: Stellen, an denen der Zähler kleiner wird – (Zeit, vorher, nachher)."""
    return [(b.SourceTimestamp, a.Value.Value, b.Value.Value)
            for a, b in zip(werte, werte[1:]) if b.Value.Value < a.Value.Value]


async def main(minute):
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        gewicht = await station.get_child_from_string(f"{ns}:Gewicht")
        stueck = await station.get_child_from_string(f"{ns}:Stueck")
        jetzt = datetime.now(UTC)

        # Übung 1
        werte = [dv.Value.Value for dv in await gewicht.read_raw_history(jetzt - timedelta(seconds=10), jetzt)]
        print(f"Gewicht, letzte 10 s: {len(werte)} Werte, Mittel {sum(werte) / len(werte):.1f} g,"
              f" min {min(werte)} g, max {max(werte)} g")

        # Übung 2
        von = jetzt - timedelta(seconds=minute)
        zaehler = await stueck.read_raw_history(von, jetzt)
        flaschen = zaehler[-1].Value.Value - zaehler[0].Value.Value
        print(f"Zähler-Historie ab {zaehler[0].SourceTimestamp:%H:%M:%S}, gefragt ab {von:%H:%M:%S}")
        typ = await client.nodes.base_event_type.get_child_from_string(f"{ns}:FlascheAussortiertEventType")
        ereignisse = await station.read_event_history(von, jetzt, evtypes=[typ.nodeid])
        print(f"Letzte {minute} s: {flaschen} Flaschen laut Zähler, {len(ereignisse)} aussortiert,"
              f" Quote {100 * len(ereignisse) / flaschen:.1f} %")

        # Übung 4
        alle = await stueck.read_raw_history(jetzt - timedelta(hours=1), jetzt)
        for zeit, vorher, nachher in ruecksprunge(alle):
            print(f"Rücksprung um {zeit:%H:%M:%S}: {vorher} -> {nachher}")
        print("Rücksprünge:", len(ruecksprunge(alle)))


asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 60))
