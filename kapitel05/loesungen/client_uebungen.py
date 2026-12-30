"""Kapitel 5, Übungen 1 bis 4."""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from asyncua import Client, ua  # noqa: E402

from client import NS_URI, URL, instanzen_suchen, ist_untertyp  # noqa: E402


async def stationen(client, start, basis_id):
    """Übung 4: alle Objekte vom Typ basis_id oder einem Untertyp, ohne Namen."""
    treffer = []
    for k in await start.get_children(nodeclassmask=ua.NodeClass.Object):
        if k.nodeid.NamespaceIndex == 0:
            continue
        if await ist_untertyp(client, await k.read_type_definition(), basis_id):
            treffer.append(k)
        treffer += await stationen(client, k, basis_id)
    return treffer


async def summe_stueck(client, ns, typ_id):
    summe = 0
    for st in await stationen(client, client.nodes.objects, typ_id):
        summe += await (await st.get_child_from_string(f"{ns}:Stueck")).read_value()
    return summe


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        typ = await client.nodes.base_object_type.get_child_from_string(f"{ns}:AbfuellstationType")
        linie = await client.nodes.objects.get_child_from_string(f"{ns}:Linie1")
        for st in await linie.get_children():
            name = (await st.read_browse_name()).Name
            soll = await st.get_child_from_string(f"{ns}:Sollgewicht")
            await soll.write_value(480.0, ua.VariantType.Double)
            try:
                await st.get_child_from_string(f"{ns}:Kommentar")
                kommentar = "hat Kommentar"
            except ua.uaerrors.BadNoMatch:
                kommentar = "kein Kommentar"
            print(f"{name}: Sollgewicht {await soll.read_value()} (geschrieben), {kommentar}")
        print("instanzen_suchen:", await instanzen_suchen(client, client.nodes.objects, typ.nodeid))
        print("Summe Stueck:", await summe_stueck(client, ns, typ.nodeid))


asyncio.run(main())
