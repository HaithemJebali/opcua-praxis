"""Kapitel 5, Übungen 1 und 3: Typ um Sollgewicht erweitern, zweiter Untertyp, Station4."""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from asyncua import Server, ua  # noqa: E402

from server import NS_URI, URL, typ_anlegen  # noqa: E402


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)
    typ, mit_deckel = await typ_anlegen(server, ns)

    # Übung 1: Mandatory-Variable Sollgewicht, beschreibbar
    soll = await typ.add_variable(ns, "Sollgewicht", 500.0, varianttype=ua.VariantType.Double)
    await soll.set_modelling_rule(True)
    await soll.set_writable()

    # Übung 3: zweiter Untertyp mit Etiketten
    etikett = await typ.add_object_type(ns, "AbfuellstationMitEtikettiererType")
    etiketten = await etikett.add_variable(ns, "Etiketten", 0, varianttype=ua.VariantType.Int32)
    await etiketten.set_modelling_rule(True)

    linie = await server.nodes.objects.add_folder(ns, "Linie1")
    stationen = [
        await linie.add_object(ns, "Station1", objecttype=typ.nodeid),
        await linie.add_object(ns, "Station2", objecttype=mit_deckel.nodeid),
        await linie.add_object(ns, "Station3", objecttype=typ.nodeid, instantiate_optional=False),
        await linie.add_object(ns, "Station4", objecttype=etikett.nodeid),
    ]
    for st, n in zip(stationen, (10, 20, 30, 40)):
        await (await st.get_child_from_string(f"{ns}:Stueck")).write_value(n, ua.VariantType.Int32)
    async with server:
        while True:
            await asyncio.sleep(1)


asyncio.run(main())
