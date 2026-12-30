"""Kapitel 3, Übungen 2 bis 4: Server-Varianten.

  --string-ids   alle Variablen mit String-NodeIds (Übung 2)
  --zweiter-ns   vor der Abfüllstation einen weiteren Namensraum anmelden (Übung 3)
  --schreibbar   nur Charge zum Schreiben freigeben (Übung 4)
"""
import asyncio
import sys

from asyncua import Server, ua

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"


async def variable(eltern, ns, pfad, name, wert, typ):
    if "--string-ids" in sys.argv:
        return await eltern.add_variable_with_id(ua.NodeId(f"{pfad}.{name}", ns), ua.QualifiedName(name, ns), ua.Variant(wert, typ))
    return await eltern.add_variable(ns, name, wert, varianttype=typ)


async def objekt(eltern, ns, pfad, name):
    if "--string-ids" in sys.argv:
        return await eltern.add_object_with_id(ua.NodeId(f"{pfad}.{name}" if pfad else name, ns), ua.QualifiedName(name, ns))
    return await eltern.add_object(ns, name)


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    if "--zweiter-ns" in sys.argv:
        await server.register_namespace("http://example.org/test")
    ns = await server.register_namespace("http://example.org/abfuellstation")
    station = await objekt(server.nodes.objects, ns, "", "Abfuellstation")
    band = await objekt(station, ns, "Abfuellstation", "Band")
    await variable(band, ns, "Abfuellstation.Band", "Laeuft", False, ua.VariantType.Boolean)
    waage = await objekt(station, ns, "Abfuellstation", "Waage")
    await variable(waage, ns, "Abfuellstation.Waage", "Gewicht", 0.0, ua.VariantType.Double)
    await variable(station, ns, "Abfuellstation", "Stueck", 0, ua.VariantType.Int32)
    charge = await station.add_variable_with_id(ua.NodeId("Abfuellstation.Charge", ns), ua.QualifiedName("Charge", ns),
                                                ua.Variant("C-0001", ua.VariantType.String))
    if "--schreibbar" in sys.argv:
        await charge.set_writable()
    async with server:
        print("Server läuft.", flush=True)
        while True:
            await asyncio.sleep(1)


asyncio.run(main())
