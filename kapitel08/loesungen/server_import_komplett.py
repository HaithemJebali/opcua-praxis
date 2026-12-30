"""Kapitel 8, Übung 4: zweiter Server, der nur die NodeSet-Datei lädt."""
import asyncio

from asyncua import Server

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    await server.import_xml("modell_komplett.xml")
    await server.load_data_type_definitions()
    async with server:
        print("Server läuft.", flush=True)
        while True:
            await asyncio.sleep(1)


asyncio.run(main())
