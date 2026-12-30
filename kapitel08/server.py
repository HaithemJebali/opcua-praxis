"""Kapitel 8: Server mit Aufzählung und Struktur."""
import asyncio
import logging
import sys

from asyncua import Server, ua

from modell import NS_URI, datentypen_anlegen

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)
    betriebsart, rezept_typ = await datentypen_anlegen(server, ns)

    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    rezept = ua.Rezept(Name="Apfelsaft 0,5 l", Sollgewicht=500.0, Toleranz=5.0,
                       Betriebsart=ua.Betriebsart.Automatik)
    var = await station.add_variable(ns, "Rezept", rezept, datatype=rezept_typ.nodeid)
    await var.set_writable()
    art = await station.add_variable(ns, "Betriebsart", ua.Betriebsart.Hand, datatype=betriebsart.nodeid)
    await art.set_writable()

    if "--export" in sys.argv:
        # Datentypen samt ihren Encoding-Knoten exportieren
        knoten = [betriebsart, rezept_typ]
        knoten += await rezept_typ.get_referenced_nodes(refs=ua.NodeIds.HasEncoding)
        await server.export_xml(knoten, "abfuellstation.xml")
        print("exportiert:", [(await k.read_browse_name()).Name for k in knoten])
        return
    async with server:
        while True:
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
