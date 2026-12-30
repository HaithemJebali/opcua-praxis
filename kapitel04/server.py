"""Kapitel 4: Datentypen, Werte, Status und Zeitstempel."""
import asyncio
from datetime import datetime, timezone

from asyncua import Server, ua
from asyncua.common.instantiate_util import instantiate

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"


def unit_id(common_code):
    """UnitId aus dem UNECE-Code berechnen (Teil 8, Abschnitt 5.6.4.4)."""
    wert = 0
    for zeichen in common_code:
        wert = (wert << 8) | ord(zeichen)
    return wert


async def aufbauen(server):
    ns = await server.register_namespace("http://example.org/abfuellstation")
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")

    # Sollwert: Clients dürfen ihn schreiben
    soll = await station.add_variable(ns, "Sollgewicht", 500.0, varianttype=ua.VariantType.Double)
    await soll.set_writable()

    # Feld: die letzten fünf Gewichte
    feld = await station.add_variable(ns, "LetzteGewichte", [498.7, 501.2, 499.9, 500.4, 502.0],
                                      varianttype=ua.VariantType.Double)
    await feld.write_value_rank(1)            # genau eine Dimension
    await feld.write_array_dimensions([5])    # höchstens fünf Einträge

    # Gewicht als AnalogItem mit Messbereich und Einheit
    analog_typ = server.get_node(ua.NodeIds.AnalogItemType)
    gewicht, *_ = await instantiate(station, analog_typ, bname=ua.QualifiedName("Gewicht", ns), ns=ns)
    await gewicht.write_value(0.0, ua.VariantType.Double)
    await (await gewicht.get_child_from_string("0:EURange")).write_value(
        ua.Range(Low=0.0, High=1000.0), ua.VariantType.ExtensionObject)
    gramm = ua.EUInformation(NamespaceUri="http://www.opcfoundation.org/UA/units/un/cefact",
                             UnitId=unit_id("GRM"),  # Gramm
                             DisplayName=ua.LocalizedText("g"), Description=ua.LocalizedText("Gramm"))
    await (await gewicht.get_child_from_string("0:EngineeringUnits")).write_value(
        gramm, ua.VariantType.ExtensionObject)

    # Waage meldet einen unsicheren Wert mit eigenem Zeitstempel
    roh = await station.add_variable(ns, "Rohwert", 0.0, varianttype=ua.VariantType.Double)
    await roh.write_data_value(ua.DataValue(
        ua.Variant(3.1, ua.VariantType.Double),
        StatusCode=ua.StatusCode(ua.StatusCodes.UncertainSensorNotAccurate),
        SourceTimestamp=datetime(2026, 12, 28, 8, 0, tzinfo=timezone.utc)))
    return ns


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    await aufbauen(server)
    async with server:
        while True:
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
