"""Kapitel 5: ein eigener Objekttyp für die Abfüllstation und zwei Instanzen."""
import asyncio
import logging

from asyncua import Server, ua
from asyncua.common.instantiate_util import instantiate

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


async def typ_anlegen(server, ns):
    basis = server.nodes.base_object_type
    typ = await basis.add_object_type(ns, "AbfuellstationType")

    stueck = await typ.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32)
    await stueck.set_modelling_rule(True)            # Mandatory
    gewicht = await typ.add_variable(ns, "Gewicht", 0.0, varianttype=ua.VariantType.Double)
    await gewicht.set_modelling_rule(True)
    hersteller = await typ.add_property(ns, "Hersteller", "", varianttype=ua.VariantType.String)
    await hersteller.set_modelling_rule(True)
    kommentar = await typ.add_variable(ns, "Kommentar", "", varianttype=ua.VariantType.String)
    await kommentar.set_modelling_rule(False)        # Optional
    band = await typ.add_object(ns, "Band")
    await band.set_modelling_rule(True)
    laeuft = await band.add_variable(ns, "Laeuft", False, varianttype=ua.VariantType.Boolean)
    await laeuft.set_modelling_rule(True)

    # Untertyp: eine Station mit zusätzlicher Verschließeinheit
    mit_deckel = await typ.add_object_type(ns, "AbfuellstationMitVerschliesserType")
    deckel = await mit_deckel.add_variable(ns, "Deckel", 0, varianttype=ua.VariantType.Int32)
    await deckel.set_modelling_rule(True)
    return typ, mit_deckel


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)
    typ, mit_deckel = await typ_anlegen(server, ns)

    linie = await server.nodes.objects.add_folder(ns, "Linie1")
    st1 = await linie.add_object(ns, "Station1", objecttype=typ.nodeid)
    st2 = await linie.add_object(ns, "Station2", objecttype=mit_deckel.nodeid)
    # Station3 ohne optionale Bestandteile
    await linie.add_object(ns, "Station3", objecttype=typ.nodeid, instantiate_optional=False)
    await (await st1.get_child_from_string(f"{ns}:Hersteller")).write_value("Muster GmbH", ua.VariantType.String)
    await (await st2.get_child_from_string(f"{ns}:Hersteller")).write_value("Beispiel AG", ua.VariantType.String)

    async with server:
        while True:
            await asyncio.sleep(1)
            for st in (st1, st2):
                s = await st.get_child_from_string(f"{ns}:Stueck")
                await s.write_value(await s.read_value() + 1, ua.VariantType.Int32)


if __name__ == "__main__":
    asyncio.run(main())
