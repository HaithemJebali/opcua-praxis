"""Kapitel 3, Übung 3: den Namensraum-Index nachschlagen statt fest 2 zu schreiben."""
import asyncio

from asyncua import Client


async def main():
    async with Client("opc.tcp://localhost:4840/abfuellstation/") as client:
        try:
            await client.nodes.objects.get_child_from_string("2:Abfuellstation/2:Stueck")
            print("Mit fester 2: gefunden")
        except Exception as e:
            print("Mit fester 2:", type(e).__name__)
        ns = await client.get_namespace_index("http://example.org/abfuellstation")
        stueck = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation/{ns}:Stueck")
        print(f"Index {ns}: Stueck =", await stueck.read_value())


asyncio.run(main())
