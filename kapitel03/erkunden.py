"""Kapitel 3: Den Adressraum mit einem Client erkunden."""
import asyncio
from asyncua import Client, ua

URL = "opc.tcp://localhost:4840/abfuellstation/"


async def baum(knoten, tiefe=0):
    name = (await knoten.read_browse_name()).to_string()
    klasse = (await knoten.read_node_class()).name
    print(f"{'  ' * tiefe}{name}  [{klasse}, {knoten.nodeid.to_string()}]")
    for kind in await knoten.get_children():
        await baum(kind, tiefe + 1)


async def main():
    async with Client(URL) as client:
        print("Namensräume:")
        for i, uri in enumerate(await client.get_namespace_array()):
            print(f"  {i}: {uri}")
        print()
        station = await client.nodes.objects.get_child_from_string("2:Abfuellstation")
        await baum(station)
        print()
        print("Referenzen von Abfuellstation:")
        for ref in await station.get_references(refs=ua.NodeIds.References, direction=ua.BrowseDirection.Both):
            typ = (await client.get_node(ref.ReferenceTypeId).read_browse_name()).Name
            richtung = "->" if ref.IsForward else "<-"
            print(f"  {richtung} {typ:20s} {ref.BrowseName.to_string()}")
        print()
        charge = client.get_node(ua.NodeId.from_string("ns=2;s=Abfuellstation.Charge"))
        print("Charge über NodeId gelesen:", await charge.read_value())


if __name__ == "__main__":
    asyncio.run(main())
