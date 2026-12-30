"""Kapitel 12: ein TCP-Zwischenstück, mit dem sich ein Netzausfall nachstellen lässt.

python3 proxy.py 4841 4840   leitet localhost:4841 nach localhost:4840 weiter.
Eine Zeile "trennen N" auf der Standardeingabe trennt alle Verbindungen und
nimmt N Sekunden lang keine neuen an.
"""
import asyncio
import sys
import time

verbindungen = set()
gesperrt_bis = 0.0


async def weiter(r, w):
    try:
        while data := await r.read(65536):
            w.write(data)
            await w.drain()
    except (ConnectionError, asyncio.CancelledError):
        pass
    finally:
        w.close()


async def neue_verbindung(cr, cw, ziel_port):
    if time.monotonic() < gesperrt_bis:
        cw.close()
        return
    try:
        sr, sw = await asyncio.open_connection("127.0.0.1", ziel_port)
    except OSError:                       # Server läuft gerade nicht
        cw.close()
        return
    paar = (cw, sw)
    verbindungen.add(paar)
    await asyncio.gather(weiter(cr, sw), weiter(sr, cw))
    verbindungen.discard(paar)


async def steuerung():
    global gesperrt_bis
    loop = asyncio.get_running_loop()
    while True:
        zeile = await loop.run_in_executor(None, sys.stdin.readline)
        if not zeile:
            await asyncio.sleep(3600)
        teile = zeile.split()
        if teile and teile[0] == "trennen":
            gesperrt_bis = time.monotonic() + float(teile[1])
            for a, b in list(verbindungen):
                a.transport.abort()
                b.transport.abort()
            print("getrennt", flush=True)


async def main():
    eigen, ziel = int(sys.argv[1]), int(sys.argv[2])
    srv = await asyncio.start_server(lambda r, w: neue_verbindung(r, w, ziel), "127.0.0.1", eigen)
    async with srv:
        await steuerung()


if __name__ == "__main__":
    asyncio.run(main())
