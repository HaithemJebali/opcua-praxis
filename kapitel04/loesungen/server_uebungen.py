"""Kapitel 4, Übungen 2 und 3: Server aus dem Kapitel mit Chargengewicht und Sensorfehler."""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from asyncua import Server, ua  # noqa: E402
from asyncua.common.instantiate_util import instantiate  # noqa: E402

from server import URL, aufbauen, unit_id  # noqa: E402


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await aufbauen(server)
    station = await server.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")

    # Übung 2: Chargengewicht in Kilogramm
    print("UnitId KGM:", unit_id("KGM"), flush=True)
    analog_typ = server.get_node(ua.NodeIds.AnalogItemType)
    charge, *_ = await instantiate(station, analog_typ, bname=ua.QualifiedName("Chargengewicht", ns), ns=ns)
    await charge.write_value(0.0, ua.VariantType.Double)
    kilo = ua.EUInformation(NamespaceUri="http://www.opcfoundation.org/UA/units/un/cefact",
                            UnitId=unit_id("KGM"), DisplayName=ua.LocalizedText("kg"),
                            Description=ua.LocalizedText("Kilogramm"))
    await (await charge.get_child_from_string("0:EngineeringUnits")).write_value(kilo, ua.VariantType.ExtensionObject)
    await (await charge.get_child_from_string("0:EURange")).write_value(
        ua.Range(Low=0.0, High=500.0), ua.VariantType.ExtensionObject)

    # Übung 3: Sensorfehler
    roh = await station.get_child_from_string(f"{ns}:Rohwert")
    await roh.write_data_value(ua.DataValue(ua.Variant(0.0, ua.VariantType.Double),
                                            StatusCode=ua.StatusCode(ua.StatusCodes.BadSensorFailure)))
    async with server:
        while True:
            await asyncio.sleep(1)


asyncio.run(main())
