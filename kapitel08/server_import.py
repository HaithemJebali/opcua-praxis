"""Kapitel 8: ein zweiter Server übernimmt die Datentypen aus der NodeSet-Datei."""
import asyncio
import logging

from asyncua import Server, ua

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    await server.import_xml("abfuellstation.xml")      # legt auch den Namensraum an
    ns = await server.get_namespace_index(NS_URI)
    rezept_typ = await server.nodes.base_structure_type.get_child_from_string(f"{ns}:Rezept")

    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    rezept = ua.Rezept(Name="Orangensaft 1 l", Sollgewicht=1000.0, Toleranz=8.0,
                       Betriebsart=ua.Betriebsart.Hand)
    var = await station.add_variable(ns, "Rezept", rezept, datatype=rezept_typ.nodeid)
    await var.set_writable()
    art = await station.add_variable(ns, "Betriebsart", ua.Betriebsart.Hand,
                                     datatype=(await server.nodes.enum_data_type.get_child_from_string(f"{ns}:Betriebsart")).nodeid)
    await art.set_writable()
    async with server:
        while True:
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
