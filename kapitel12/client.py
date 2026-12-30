"""Kapitel 12: ein Client, der Netzausfälle und Neustarts übersteht."""
import asyncio
import logging
import sys
import time

from asyncua import Client, ua
from asyncua.common.subscription import DataChangeEvent, StatusChangeEvent

URL = sys.argv[1] if len(sys.argv) > 1 else "opc.tcp://localhost:4841/abfuellstation/"
DAUER = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
NS_URI = "urn:beispiel:abfuellstation"
T0 = time.monotonic()


def log(text):
    print(f"[{time.monotonic() - T0:5.1f} s] {text}", flush=True)


class Wiederverbunden(logging.Handler):
    """Gibt die Meldung von asyncua aus, wenn die Verbindung wieder steht."""

    def emit(self, record):
        if record.getMessage().startswith("Reconnected successfully"):
            log(record.getMessage())


async def verbindung_verloren(fehler):
    log(f"Verbindung verloren: {type(fehler).__name__}")


async def main():
    lg = logging.getLogger("asyncua.client.client")
    lg.setLevel(logging.INFO)
    lg.addHandler(Wiederverbunden())
    lg.propagate = False
    client = Client(URL, timeout=2, watchdog_intervall=1.0, auto_reconnect=True, reconnect_max_delay=2.0)
    client.connection_lost_callback = verbindung_verloren
    async with client:
        ns = await client.get_namespace_index(NS_URI)
        stueck = client.get_node(ua.NodeId("Abfuellstation.Stueck", ns))
        sub = await client.create_subscription(500)
        await sub.subscribe_data_change(stueck, sampling_interval=100, queuesize=1000)

        werte = []
        nachgeholt = 0
        ende = time.monotonic() + DAUER
        while (rest := ende - time.monotonic()) > 0:
            ev = await sub.next_event(timeout=rest)
            if isinstance(ev, DataChangeEvent):
                werte.append(ev.value)
                nachgeholt += ev.replayed
            elif isinstance(ev, StatusChangeEvent):
                log(f"Status der Subscription: {ev.notification.Status.name}")

        # Lücken und Rücksprünge in der Folge suchen
        luecken = [(a, b) for a, b in zip(werte, werte[1:]) if b != a + 1]
        log(f"{len(werte)} Werte, von {werte[0]} bis {werte[-1]}, nachgeholt {nachgeholt}")
        log(f"Unstetigkeiten: {luecken}")
        log(f"Lesen nach allem: {await stueck.read_value()}")


if __name__ == "__main__":
    asyncio.run(main())
