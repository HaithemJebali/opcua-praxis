"""Kapitel 5: Instanzen über ihren Typ finden und erkunden."""
import asyncio

from asyncua import Client, ua

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


async def kinder(knoten, einzug="  "):
    for k in await knoten.get_children():
        name = (await k.read_browse_name()).to_string()
        klasse = (await k.read_node_class()).name
        print(f"{einzug}{name} ({klasse})")
        if klasse == "Object":
            await kinder(k, einzug + "  ")


async def ist_untertyp(client, typ_id, basis_id):
    """Wahr, wenn typ_id gleich basis_id ist oder davon abgeleitet."""
    while typ_id != basis_id:
        eltern = await client.get_node(typ_id).get_referenced_nodes(
            refs=ua.NodeIds.HasSubtype, direction=ua.BrowseDirection.Inverse)
        if not eltern:
            return False
        typ_id = eltern[0].nodeid
    return True


async def instanzen_suchen(client, start, basis_id):
    treffer = []
    for k in await start.get_children(nodeclassmask=ua.NodeClass.Object):
        if k.nodeid.NamespaceIndex == 0:
            continue                      # Standardknoten wie Server überspringen
        if await ist_untertyp(client, await k.read_type_definition(), basis_id):
            treffer.append((await k.read_browse_name()).Name)
        treffer += await instanzen_suchen(client, k, basis_id)
    return treffer


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        typ = await client.nodes.base_object_type.get_child_from_string(f"{ns}:AbfuellstationType")
        print("Typ:", typ.nodeid.to_string())
        print("Untertypen:", [(await t.read_browse_name()).Name for t in await typ.get_children(refs=ua.NodeIds.HasSubtype)])

        linie = await client.nodes.objects.get_child_from_string(f"{ns}:Linie1")
        for st in await linie.get_children():
            name = (await st.read_browse_name()).Name
            typdef = client.get_node(await st.read_type_definition())
            print(f"{name}: Typ {(await typdef.read_browse_name()).Name}")
            await kinder(st)
            hersteller = await (await st.get_child_from_string(f"{ns}:Hersteller")).read_value()
            print("  Hersteller =", hersteller)

        # Alle Stationen finden: Typ jedes Objekts prüfen, Untertypen eingeschlossen
        gefunden = await instanzen_suchen(client, client.nodes.objects, typ.nodeid)
        print("Instanzen von AbfuellstationType (mit Untertypen):", gefunden)

        # Modellierungsregeln im Typ
        for k in await typ.get_children(refs=ua.NodeIds.Aggregates):
            regel = await k.get_referenced_nodes(refs=ua.NodeIds.HasModellingRule)
            r = (await regel[0].read_browse_name()).Name if regel else "-"
            print(f"  im Typ: {(await k.read_browse_name()).Name}: {r}")


if __name__ == "__main__":
    asyncio.run(main())
