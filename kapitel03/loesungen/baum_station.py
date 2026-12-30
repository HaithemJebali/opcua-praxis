"""Kapitel 3, Übung 2: Baum der Abfüllstation (Funktion baum aus erkunden.py)."""
import asyncio

from asyncua import Client


async def baum(knoten, tiefe=0):
    name = (await knoten.read_browse_name()).to_string()
    klasse = (await knoten.read_node_class()).name
    print(f"{'  ' * tiefe}{name}  [{klasse}, {knoten.nodeid.to_string()}]")
    for kind in await knoten.get_children():
        await baum(kind, tiefe + 1)


async def main():
    async with Client("opc.tcp://localhost:4840/abfuellstation/") as client:
        await baum(await client.nodes.objects.get_child_from_string("2:Abfuellstation"))


asyncio.run(main())
