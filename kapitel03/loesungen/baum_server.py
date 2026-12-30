"""Kapitel 3, Übung 1: den Standardknoten Server bis Tiefe 1 ausgeben."""
import asyncio

from asyncua import Client, ua


async def baum(knoten, tiefe=0, max_tiefe=1):
    name = (await knoten.read_browse_name()).to_string()
    klasse = (await knoten.read_node_class()).name
    print(f"{'  ' * tiefe}{name}  [{klasse}, {knoten.nodeid.to_string()}]")
    if tiefe < max_tiefe:
        for kind in await knoten.get_children():
            await baum(kind, tiefe + 1, max_tiefe)


async def main():
    async with Client("opc.tcp://localhost:4840/abfuellstation/") as client:
        await baum(client.get_node(ua.NodeId(2253)))


asyncio.run(main())
