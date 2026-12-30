"""Kapitel 10, Übungen 1 bis 4 (gegen den Server aus dem Kapitel)."""
import asyncio
import time

from asyncua import Client
from asyncua.common.subscription import DataChangeEvent

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


async def sammeln(sub, dauer):
    werte = []
    ende = time.monotonic() + dauer
    while (rest := ende - time.monotonic()) > 0:
        ev = await sub.next_event(timeout=rest)
        if isinstance(ev, DataChangeEvent):
            werte.append(ev)
    return werte


async def sammeln_iterator(sub, anzahl):
    """Übung 3: dieselbe Aufgabe mit async for."""
    werte = []
    async for ev in sub:
        if isinstance(ev, DataChangeEvent):
            werte.append(ev.value)
            if len(werte) == anzahl:
                break
    return werte


class Handler:
    """Übung 4: Rückrufe statt Warteschlange."""
    def __init__(self):
        self.werte = []

    def datachange_notification(self, node, val, data):
        self.werte.append(val)


def luecken(werte):
    """Sägezahn: Schritt +0,2 oder Rücksprung von 504,8 auf 495,0 – alles andere ist eine Lücke."""
    return [(a, b) for a, b in zip(werte, werte[1:]) if round(b - a, 1) not in (0.2, -9.8)]


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        gewicht = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation/{ns}:Gewicht")

        # Übung 1: Totband 0,5 g, Warteschlange 1
        sub = await client.create_subscription(500)
        await sub.deadband_monitor(gewicht, 0.5, queuesize=1)
        meldungen = await sammeln(sub, 5)
        await sub.delete()
        for ev in meldungen[:4]:
            zeit = ev.data.monitored_item.Value.SourceTimestamp
            print(f"  {zeit:%H:%M:%S.%f}"[:-3], ev.value)
        werte = [ev.value for ev in meldungen]
        print("Totband 0,5 g: Sprünge", sorted({round(b - a, 1) for a, b in zip(werte, werte[1:])}))

        # Übung 2: Meldeintervall 1 s, jeder Wert
        sub = await client.create_subscription(1000)
        await sub.subscribe_data_change(gewicht, sampling_interval=100, queuesize=20)
        werte = [ev.value for ev in await sammeln(sub, 10)]
        await sub.delete()
        print(f"Meldeintervall 1 s, Warteschlange 20: {len(werte)} Werte in 10 s, Lücken: {luecken(werte)}")

        # Übung 3: async for, nach 20 Meldungen Schluss
        sub = await client.create_subscription(100)
        await sub.subscribe_data_change(gewicht, sampling_interval=100, queuesize=1)
        werte = await sammeln_iterator(sub, 20)
        await sub.delete()
        print(f"async for: {len(werte)} Werte, erster {werte[0]}, letzter {werte[-1]}")

        # Übung 4: Handler-Objekt
        handler = Handler()
        sub = await client.create_subscription(100, handler)
        await sub.subscribe_data_change(gewicht, sampling_interval=100, queuesize=1)
        await asyncio.sleep(2)
        await sub.delete()
        print(f"Handler: {len(handler.werte)} Werte in 2 s, Lücken: {luecken(handler.werte)}")


asyncio.run(main())
