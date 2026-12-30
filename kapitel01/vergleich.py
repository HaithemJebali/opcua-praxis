"""Kapitel 1: Was ein OPC-UA-Client über einen Wert erfährt."""
import asyncio
from asyncua import Client, Server, ua

URL = "opc.tcp://127.0.0.1:4840/abfuellstation/"


async def server_starten():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace("http://example.org/abfuellstation")
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    gewicht = await station.add_variable(ns, "Gewicht", 498.7)
    await gewicht.write_attribute(ua.AttributeIds.Description,
                                  ua.DataValue(ua.Variant(ua.LocalizedText("Gewicht der Flasche auf der Waage in Gramm", "de"), ua.VariantType.LocalizedText)))
    await server.start()
    return server


async def main():
    server = await server_starten()
    try:
        async with Client(URL) as client:
            station = await client.nodes.objects.get_child_from_string("2:Abfuellstation")
            gewicht = await station.get_child_from_string("2:Gewicht")
            print("NodeId:      ", gewicht.nodeid.to_string())
            print("BrowseName:  ", (await gewicht.read_browse_name()).to_string())
            print("Beschreibung:", (await gewicht.read_description()).Text)
            typ = await client.get_node(await gewicht.read_data_type()).read_browse_name()
            print("Datentyp:    ", typ.Name)
            dv = await gewicht.read_data_value()
            print("Wert:        ", dv.Value.Value)
            print("Status:      ", dv.StatusCode.name)
            print("Zeitstempel: ", "vorhanden" if dv.SourceTimestamp else "fehlt")
    finally:
        await server.stop()


if __name__ == "__main__":
    asyncio.run(main())
