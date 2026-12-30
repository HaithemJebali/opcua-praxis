"""Kapitel 12, Übungen 1 bis 4: der Client aus dem Kapitel mit Schaltern.

python3 client_uebungen.py URL DAUER [--queue N] [--ohne-reconnect] [--historie]
"""
import asyncio
import logging
import sys
import time
from datetime import UTC, datetime

from asyncua import Client, ua
from asyncua.common.subscription import DataChangeEvent, StatusChangeEvent

URL, DAUER = sys.argv[1], float(sys.argv[2])
QUEUE = int(sys.argv[sys.argv.index("--queue") + 1]) if "--queue" in sys.argv else 1000
NS_URI = "urn:beispiel:abfuellstation"
T0 = time.monotonic()
neue_session = asyncio.Event()


def log(text):
    print(f"[{time.monotonic() - T0:5.1f} s] {text}", flush=True)


class Wiederverbunden(logging.Handler):
    def emit(self, record):
        text = record.getMessage()
        if text.startswith("Reconnected successfully"):
            log(text)
            if "recreated" in text:
                neue_session.set()


async def verbindung_verloren(fehler):
    log(f"Verbindung verloren: {type(fehler).__name__}")


async def main():
    lg = logging.getLogger("asyncua.client.client")
    lg.setLevel(logging.INFO)
    lg.addHandler(Wiederverbunden())
    lg.propagate = False
    client = Client(URL, timeout=2, watchdog_intervall=1.0, auto_reconnect="--ohne-reconnect" not in sys.argv,
                    reconnect_max_delay=2.0)
    client.connection_lost_callback = verbindung_verloren
    async with client:
        ns = await client.get_namespace_index(NS_URI)
        stueck = client.get_node(ua.NodeId("Abfuellstation.Stueck", ns))
        sub = await client.create_subscription(500)
        await sub.subscribe_data_change(stueck, sampling_interval=100, queuesize=QUEUE)
        werte, zeiten = [], []
        nachgeholt = 0
        ende = time.monotonic() + DAUER
        while (rest := ende - time.monotonic()) > 0:
            try:
                ev = await sub.next_event(timeout=rest)
            except Exception as e:                   # noqa: BLE001 – Übung 4: was kommt hier an?
                log(f"next_event: {type(e).__name__}")
                break
            if isinstance(ev, DataChangeEvent):
                if "--historie" in sys.argv and neue_session.is_set():
                    # Übung 3: Lücke zwischen dem letzten Wert vor und dem ersten nach dem Wiederaufbau füllen
                    neue_session.clear()
                    von = zeiten[-1]
                    bis = ev.data.monitored_item.Value.SourceTimestamp
                    historie = await stueck.read_raw_history(von, bis)
                    fehlend = [dv.Value.Value for dv in historie if von < dv.SourceTimestamp < bis]
                    log(f"aus der Historie nachgelesen: {len(fehlend)} Werte, {fehlend[:3]} … {fehlend[-3:]}")
                    werte += fehlend
                werte.append(ev.value)
                zeiten.append(ev.data.monitored_item.Value.SourceTimestamp)
                nachgeholt += ev.replayed
            elif isinstance(ev, StatusChangeEvent):
                log(f"Status der Subscription: {ev.notification.Status.name}")
        luecken = [(a, b) for a, b in zip(werte, werte[1:]) if b != a + 1]
        log(f"{len(werte)} Werte, von {werte[0]} bis {werte[-1]}, nachgeholt {nachgeholt}")
        log(f"Unstetigkeiten: {luecken}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:                           # noqa: BLE001
        log(f"Programm beendet mit {type(e).__name__}: {e}")
