"""Kapitel 10: Abonnements – Abtasten, Melden, Totband, Warteschlange."""
import asyncio
import time

from asyncua import Client, ua
from asyncua.common.subscription import DataChangeEvent

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
DAUER = 5.0


async def sammeln(sub, dauer):
    """Alle Datenänderungen einer Subscription für `dauer` Sekunden einsammeln."""
    werte = []
    ende = time.monotonic() + dauer
    while (rest := ende - time.monotonic()) > 0:
        ev = await sub.next_event(timeout=rest)
        if isinstance(ev, DataChangeEvent):
            werte.append(ev.value)
    return werte


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        gewicht = await station.get_child_from_string(f"{ns}:Gewicht")
        laeuft = await station.get_child_from_string(f"{ns}:Laeuft")

        # 1. Abfragen (Polling) einmal pro Sekunde
        abgefragt = []
        for _ in range(5):
            abgefragt.append(await gewicht.read_value())
            await asyncio.sleep(1)
        print("Polling, 5 Lesungen:", abgefragt)

        # 2. Subscription, Warteschlange 1: ein Wert je Meldeintervall
        sub = await client.create_subscription(500)
        print("Subscription: Intervall", sub.parameters.RequestedPublishingInterval, "ms,",
              "LifetimeCount", sub.parameters.RequestedLifetimeCount,
              "MaxKeepAliveCount", sub.parameters.RequestedMaxKeepAliveCount)
        await sub.subscribe_data_change(gewicht, sampling_interval=100, queuesize=1)
        einzeln = await sammeln(sub, DAUER)
        await sub.delete()
        print(f"Warteschlange 1: {len(einzeln)} Meldungen in {DAUER:.0f} s")

        # 3. Warteschlange 0: asyncua macht daraus 10 000
        sub = await client.create_subscription(500)
        await sub.subscribe_data_change(gewicht, sampling_interval=100, queuesize=0)
        alle = await sammeln(sub, DAUER)
        await sub.delete()
        print(f"Warteschlange 0: {len(alle)} Meldungen")

        # 3a. Abtastintervall 1000 ms – der asyncua-Server meldet trotzdem jede Änderung
        sub = await client.create_subscription(500)
        await sub.subscribe_data_change(gewicht, sampling_interval=1000, queuesize=0)
        langsam = await sammeln(sub, DAUER)
        await sub.delete()
        print(f"Abtastung 1000 ms, Warteschlange 0: {len(langsam)} Meldungen")

        # 4. Totband (absolut 1,0 g)
        sub = await client.create_subscription(500)
        await sub.deadband_monitor(gewicht, 1.0)
        totband = await sammeln(sub, DAUER)
        await sub.delete()
        schritte = [round(b - a, 1) for a, b in zip(totband, totband[1:])]
        print(f"Totband 1,0 g: {len(totband)} Meldungen, Sprünge {sorted(set(schritte))}")

        # 5. Prozent-Totband (asyncua 3.0.1 setzt es nicht um)
        sub = await client.create_subscription(500)
        await sub.deadband_monitor(gewicht, 10.0, deadbandtype=2)
        prozent = await sammeln(sub, DAUER)
        await sub.delete()
        print(f"Prozent-Totband 10 %: {len(prozent)} Meldungen")

        # 6. Warteschlange: langsames Melden, aber jeder Wert soll ankommen
        sub = await client.create_subscription(2000)
        await sub.subscribe_data_change(gewicht, sampling_interval=100, queuesize=50)
        mit_queue = await sammeln(sub, DAUER)
        await sub.delete()
        sub = await client.create_subscription(2000)
        await sub.subscribe_data_change(gewicht, sampling_interval=100, queuesize=1)
        ohne_queue = await sammeln(sub, DAUER)
        await sub.delete()
        print(f"Meldeintervall 2000 ms: Warteschlange 50 -> {len(mit_queue)} Werte, "
              f"Warteschlange 1 -> {len(ohne_queue)} Werte")

        # 7. Mehrere Variablen in einer Subscription
        sub = await client.create_subscription(200)
        await sub.subscribe_data_change_many([gewicht, laeuft])
        namen = {}
        ende = time.monotonic() + 7
        while (rest := ende - time.monotonic()) > 0:
            ev = await sub.next_event(timeout=rest)
            if isinstance(ev, DataChangeEvent):
                n = (await ev.node.read_browse_name()).Name
                namen.setdefault(n, []).append(ev.value)
        await sub.delete()
        print("Laeuft-Meldungen:", namen.get("Laeuft"))


if __name__ == "__main__":
    asyncio.run(main())
