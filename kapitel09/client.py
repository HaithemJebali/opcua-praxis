"""Kapitel 9: Maschinen nach OPC 40001-1 finden und identifizieren."""
import asyncio

from asyncua import Client, ua

URL = "opc.tcp://localhost:4840/abfuellstation/"
DI_URI = "http://opcfoundation.org/UA/DI/"
MACHINERY_URI = "http://opcfoundation.org/UA/Machinery/"


async def main():
    async with Client(URL) as client:
        namensraeume = await client.get_namespace_array()
        for i, uri in enumerate(namensraeume):
            print(f"  {i}: {uri}")
        di = namensraeume.index(DI_URI)
        mns = namensraeume.index(MACHINERY_URI)

        # Der Einstieg hat eine feste NodeId im Machinery-Namensraum
        machines = client.get_node(ua.NodeId(1001, mns))
        print("Einstieg:", (await machines.read_browse_name()).to_string())
        for maschine in await machines.get_children(refs=ua.NodeIds.Organizes):
            print("Maschine:", (await maschine.read_display_name()).Text)
            addins = await maschine.get_referenced_nodes(refs=ua.NodeIds.HasAddIn)
            ident = None
            for a in addins:
                if await a.read_browse_name() == ua.QualifiedName("Identification", di):
                    ident = a
            typ = client.get_node(await ident.read_type_definition())
            print("  Identification vom Typ", (await typ.read_browse_name()).Name)
            for k in await ident.get_children(refs=ua.NodeIds.HasProperty):
                wert = await k.read_value()
                if isinstance(wert, ua.LocalizedText):
                    wert = wert.Text
                print(f"  {(await k.read_browse_name()).to_string()}: {wert}")


if __name__ == "__main__":
    asyncio.run(main())
