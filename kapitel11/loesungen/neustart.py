"""Kapitel 11, Übung 3: bleibt die Historie über einen Neustart erhalten?"""
import asyncio
import os
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta

from asyncua import Client

URL = "opc.tcp://localhost:4840/abfuellstation/"


async def anzahl():
    async with Client(URL) as client:
        ns = await client.get_namespace_index("urn:beispiel:abfuellstation")
        gewicht = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation/{ns}:Gewicht")
        jetzt = datetime.now(UTC)
        return len(await gewicht.read_raw_history(jetzt - timedelta(hours=1), jetzt))


def server(*args):
    p = subprocess.Popen([sys.executable, "server_uebungen.py", *args], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
    time.sleep(5)
    return p


for art in ([], ["--ohne-speicher"]):
    db = "neustart.db"
    if os.path.exists(db):
        os.remove(db)
    p = server(db, *art)
    vorher = asyncio.run(anzahl())
    p.terminate()
    p.wait()
    p = server(db, *art)
    nachher = asyncio.run(anzahl())
    p.terminate()
    p.wait()
    print(f"{'ohne set_storage' if art else 'mit SQLite      '}: vor dem Neustart {vorher} Werte,"
          f" nach dem Neustart {nachher} Werte")
