"""Kapitel 9: die Abfüllstation nach OPC 40001-1 (Machinery) beschreiben."""
import asyncio
import logging
import os

from asyncua import Server, ua
from asyncua.common.instantiate_util import instantiate

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
DI_URI = "http://opcfoundation.org/UA/DI/"
MACHINERY_URI = "http://opcfoundation.org/UA/Machinery/"
ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nodesets")


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    # Reihenfolge: DI, IA, Machinery – jede Datei braucht die vorherigen
    for datei in ("Opc.Ua.Di.NodeSet2.xml", "Opc.Ua.IA.NodeSet2.xml", "Opc.Ua.Machinery.NodeSet2.xml"):
        await server.import_xml(os.path.join(ORDNER, datei))
    ns = await server.register_namespace(NS_URI)
    di = await server.get_namespace_index(DI_URI)
    mns = await server.get_namespace_index(MACHINERY_URI)

    machines = server.get_node(ua.NodeId(1001, mns))           # Machines-Ordner
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    await machines.add_reference(station.nodeid, ua.NodeIds.Organizes)
    await server.nodes.objects.delete_reference(station.nodeid, ua.NodeIds.Organizes)

    ident_typ = server.get_node(ua.NodeId(1012, mns))           # MachineIdentificationType
    ident, *_ = await instantiate(station, ident_typ, bname=ua.QualifiedName("Identification", di),
                                  ns=ns, instantiate_optional=False)
    # instantiate verknüpft mit HasComponent; die Spezifikation verlangt HasAddIn
    await station.delete_reference(ident.nodeid, ua.NodeIds.HasComponent)
    await station.add_reference(ident.nodeid, ua.NodeIds.HasAddIn)
    werte = {"Manufacturer": ua.LocalizedText("Muster Abfülltechnik GmbH"),
             "SerialNumber": "AF-2026-0042",
             "ProductInstanceUri": "urn:muster-abfuelltechnik.example:af500:AF-2026-0042"}
    for name, wert in werte.items():
        knoten = await ident.get_child_from_string(f"{di}:{name}")
        await knoten.write_value(wert)

    stueck = await station.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32)
    async with server:
        while True:
            await asyncio.sleep(1)
            await stueck.write_value(await stueck.read_value() + 1, ua.VariantType.Int32)


if __name__ == "__main__":
    asyncio.run(main())
