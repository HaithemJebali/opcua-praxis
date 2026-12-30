"""Kapitel 8, Übungen 1 bis 4.

  (ohne Argument)  Server mit Stoerung, Rezept mit zwei optionalen Feldern (nur Charge gesetzt)
  --export         Datentypen und das Objekt Abfuellstation mit Variablen exportieren
"""
import asyncio
import sys
from datetime import datetime, timezone

from asyncua import Server, ua
from asyncua.common.structures104 import new_enum, new_struct, new_struct_field

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)
    betriebsart = await new_enum(server, ns, "Betriebsart", ["Aus", "Hand", "Automatik"])
    rezept_typ, _ = await new_struct(server, ns, "Rezept", [
        new_struct_field("Name", ua.NodeIds.String),
        new_struct_field("Sollgewicht", ua.NodeIds.Double),
        new_struct_field("Toleranz", ua.NodeIds.Double),
        new_struct_field("Betriebsart", betriebsart.nodeid),
        new_struct_field("Bemerkung", ua.NodeIds.String, optional=True),
        new_struct_field("Charge", ua.NodeIds.String, optional=True),      # Übung 2
    ])
    stoerung_typ, _ = await new_struct(server, ns, "Stoerung", [            # Übung 1
        new_struct_field("Code", ua.NodeIds.UInt32),
        new_struct_field("Text", ua.NodeIds.String),
        new_struct_field("Zeitpunkt", ua.NodeIds.DateTime),
    ])
    await server.load_data_type_definitions()

    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    rezept = ua.Rezept(Name="Apfelsaft 0,5 l", Sollgewicht=500.0, Toleranz=5.0,
                       Betriebsart=ua.Betriebsart.Automatik, Charge="C-0815")
    await (await station.add_variable(ns, "Rezept", rezept, datatype=rezept_typ.nodeid)).set_writable()
    art = await station.add_variable(ns, "Betriebsart", ua.Betriebsart.Hand, datatype=betriebsart.nodeid)
    await art.set_writable()
    stoerung = ua.Stoerung(Code=4711, Text="Waage überlastet",
                           Zeitpunkt=datetime(2026, 12, 30, 8, 15, tzinfo=timezone.utc))
    await station.add_variable(ns, "LetzteStoerung", stoerung, datatype=stoerung_typ.nodeid)

    if "--export" in sys.argv:                                              # Übung 4
        knoten = [betriebsart, rezept_typ, stoerung_typ]
        for typ in (rezept_typ, stoerung_typ):
            knoten += await typ.get_referenced_nodes(refs=ua.NodeIds.HasEncoding)
        knoten += [station] + await station.get_children()
        await server.export_xml(knoten, "modell_komplett.xml", export_values=True)
        print("exportiert:", [(await k.read_browse_name()).Name for k in knoten])
        return
    async with server:
        print("Server läuft.", flush=True)
        while True:
            await asyncio.sleep(1)


asyncio.run(main())
