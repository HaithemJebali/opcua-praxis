"""Kapitel 9, Übungen 1 und 2: mehr Typenschild aus dem Typ, zweite Maschine."""
import asyncio
import os
import sys

from asyncua import Server, ua
from asyncua.common.instantiate_util import instantiate

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
DI_URI = "http://opcfoundation.org/UA/DI/"
MACHINERY_URI = "http://opcfoundation.org/UA/Machinery/"
ORDNER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "nodesets")


async def aus_typ(typ, name):
    """Die Property `name` (BrowseName ohne Index) im Typ oder einem seiner Obertypen suchen."""
    while True:
        for k in await typ.get_children(refs=ua.NodeIds.HasProperty):
            if (await k.read_browse_name()).Name == name:
                return k
        ober = await typ.get_referenced_nodes(refs=ua.NodeIds.HasSubtype, direction=ua.BrowseDirection.Inverse)
        if not ober:
            raise KeyError(name)
        typ = ober[0]


async def maschine(server, ns, di, mns, name, seriennummer, baujahr):
    machines = server.get_node(ua.NodeId(1001, mns))
    station = await server.nodes.objects.add_object(ns, name)
    await machines.add_reference(station.nodeid, ua.NodeIds.Organizes)
    await server.nodes.objects.delete_reference(station.nodeid, ua.NodeIds.Organizes)
    ident_typ = server.get_node(ua.NodeId(1012, mns))
    ident, *_ = await instantiate(station, ident_typ, bname=ua.QualifiedName("Identification", di),
                                  ns=ns, instantiate_optional=False)
    await station.delete_reference(ident.nodeid, ua.NodeIds.HasComponent)
    await station.add_reference(ident.nodeid, ua.NodeIds.HasAddIn)
    werte = {"Manufacturer": ua.LocalizedText("Muster Abfülltechnik GmbH"),
             "SerialNumber": seriennummer,
             "ProductInstanceUri": f"urn:muster-abfuelltechnik.example:af500:{seriennummer}"}
    for feld, wert in werte.items():
        await (await ident.get_child_from_string(f"{di}:{feld}")).write_value(wert)

    # Übung 1: optionale Properties mit BrowseName und Datentyp aus dem Typ
    for feld, wert in (("Model", ua.LocalizedText("AF 500")), ("YearOfConstruction", baujahr)):
        vorlage = await aus_typ(ident_typ, feld)
        bname = await vorlage.read_browse_name()
        datentyp = await vorlage.read_data_type()
        typ = ua.VariantType(datentyp.Identifier)          # eingebauter Typ, Namensraum 0
        await ident.add_property_with_id(ua.NodeId(f"{name}.Identification.{feld}", ns), bname,
                                 ua.Variant(wert, typ), datatype=datentyp)
    stueck = await station.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32)
    return stueck


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    for datei in ("Opc.Ua.Di.NodeSet2.xml", "Opc.Ua.IA.NodeSet2.xml", "Opc.Ua.Machinery.NodeSet2.xml"):
        await server.import_xml(os.path.join(ORDNER, datei))
    ns = await server.register_namespace(NS_URI)
    di = await server.get_namespace_index(DI_URI)
    mns = await server.get_namespace_index(MACHINERY_URI)
    zaehler = [await maschine(server, ns, di, mns, "Abfuellstation", "AF-2026-0042", 2026),
               await maschine(server, ns, di, mns, "Abfuellstation2", "AF-2026-0043", 2025)]   # Übung 2
    if "--unvollstaendig" in sys.argv:                 # Übung 3: eine Maschine ohne Seriennummer
        zaehler.append(await maschine(server, ns, di, mns, "Abfuellstation3", "", 2024))
    async with server:
        print("Server läuft.", flush=True)
        while True:
            await asyncio.sleep(1)
            for z in zaehler:
                await z.write_value(await z.read_value() + 1, ua.VariantType.Int32)


asyncio.run(main())
