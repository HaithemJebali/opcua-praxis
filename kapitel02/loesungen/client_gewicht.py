"""Kapitel 2, Übungen 1 und 2: beide Variablen lesen, Port als Argument."""
import asyncio
import sys

from asyncua import Client

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4840


async def main():
    async with Client(f"opc.tcp://localhost:{PORT}/abfuellstation/") as client:
        stueck = await client.nodes.objects.get_child_from_string("2:Abfuellstation/2:Stueck")
        gewicht = await client.nodes.objects.get_child_from_string("2:Abfuellstation/2:Gewicht")
        print("Stück:", await stueck.read_value(), "Gewicht:", await gewicht.read_value(),
              "Typ:", (await gewicht.read_data_type_as_variant_type()).name)


asyncio.run(main())
