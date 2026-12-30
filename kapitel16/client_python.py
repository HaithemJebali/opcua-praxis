"""Kapitel 16: der asyncua-Client gegen den Server in C."""
import asyncio

from asyncua import Client, ua

URL = "opc.tcp://localhost:4840"
NS_URI = "urn:beispiel:abfuellstation"


async def schreiben(knoten, wert, typ):
    """Wert ohne Zeitstempel schreiben – so verlangt es ein Server ohne TimestampWrite-Recht."""
    await knoten.write_attribute(ua.AttributeIds.Value, ua.DataValue(ua.Variant(wert, typ)))


async def main():
    async with Client(URL) as client:
        info = await client.nodes.server.get_child_from_string("0:ServerStatus/0:BuildInfo/0:ProductName")
        print("Server:", await info.read_value())
        ns = await client.get_namespace_index(NS_URI)
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        soll = await station.get_child_from_string(f"{ns}:Sollgewicht")
        stueck = await station.get_child_from_string(f"{ns}:Stueck")
        print("NodeId Sollgewicht:", soll.nodeid.to_string())
        try:
            await soll.write_value(250.0, ua.VariantType.Double)       # schickt einen SourceTimestamp mit
            print("write_value(250.0): Good")
        except ua.UaStatusCodeError as e:
            print("write_value(250.0):", ua.StatusCode(e.code).name)
        for wert, typ in ((250.0, ua.VariantType.Double), (2.0, ua.VariantType.Double), (250.0, ua.VariantType.Float)):
            try:
                await schreiben(soll, wert, typ)
                print(f"Sollgewicht {wert} als {typ.name}: Good")
            except ua.UaStatusCodeError as e:
                print(f"Sollgewicht {wert} als {typ.name}: {ua.StatusCode(e.code).name}")
        print("Sollgewicht jetzt:", await soll.read_value())
        try:
            await schreiben(stueck, 0, ua.VariantType.Int32)
        except ua.UaStatusCodeError as e:
            print("Stueck schreiben:", ua.StatusCode(e.code).name)
        try:
            await station.call_method((await station.get_child_from_string(f"{ns}:Starten")).nodeid)
            print("Starten: Good")
        except ua.UaStatusCodeError as e:
            print("Starten:", ua.StatusCode(e.code).name)
        a = await stueck.read_value()
        await asyncio.sleep(1)
        print(f"Stueck in 1 s: {a} -> {await stueck.read_value()}")


if __name__ == "__main__":
    asyncio.run(main())
