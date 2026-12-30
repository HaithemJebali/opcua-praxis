"""Kapitel 6: Methoden an der Abfüllstation."""
import asyncio
import logging

from asyncua import Server, ua, uamethod

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"

zustand = {"laeuft": False, "soll": 500.0, "auftrag": 0}


@uamethod
def starten(parent):
    if zustand["laeuft"]:
        raise ua.UaStatusCodeError(ua.StatusCodes.BadInvalidState)
    zustand["laeuft"] = True


@uamethod
def stoppen(parent):
    zustand["laeuft"] = False


def auftrag_laden(parent, sollgewicht, anzahl):
    """Ohne @uamethod: die Argumente kommen als Variant, das Ergebnis geht als CallMethodResult."""
    pruefung = [10.0 <= sollgewicht.Value <= 1000.0, anzahl.Value > 0]
    if not all(pruefung):
        return ua.CallMethodResult(
            StatusCode=ua.StatusCode(ua.StatusCodes.BadInvalidArgument),
            InputArgumentResults=[ua.StatusCode(ua.StatusCodes.Good if ok else ua.StatusCodes.BadOutOfRange)
                                  for ok in pruefung])
    zustand["soll"] = float(sollgewicht.Value)
    zustand["auftrag"] = int(anzahl.Value)
    dauer = zustand["auftrag"] * 2      # zwei Sekunden je Flasche
    return [ua.Variant(dauer, ua.VariantType.UInt32)]


def argument(name, typ, text):
    a = ua.Argument()
    a.Name = name
    a.DataType = ua.NodeId(typ)
    a.ValueRank = -1
    a.ArrayDimensions = []
    a.Description = ua.LocalizedText(text)
    return a


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    laeuft = await station.add_variable(ns, "Laeuft", False, varianttype=ua.VariantType.Boolean)
    soll = await station.add_variable(ns, "Sollgewicht", 500.0, varianttype=ua.VariantType.Double)
    auftrag = await station.add_variable(ns, "Auftrag", 0, varianttype=ua.VariantType.Int32)

    await station.add_method(ns, "Starten", starten, [], [])
    await station.add_method(ns, "Stoppen", stoppen, [], [])
    await station.add_method(
        ns, "AuftragLaden", auftrag_laden,
        [argument("Sollgewicht", ua.ObjectIds.Double, "Sollgewicht je Flasche in g"),
         argument("Anzahl", ua.ObjectIds.Int32, "Anzahl Flaschen")],
        [argument("Dauer", ua.ObjectIds.UInt32, "geschätzte Dauer in s")])

    async with server:
        while True:
            await asyncio.sleep(0.2)
            await laeuft.write_value(zustand["laeuft"], ua.VariantType.Boolean)
            await soll.write_value(zustand["soll"], ua.VariantType.Double)
            await auftrag.write_value(zustand["auftrag"], ua.VariantType.Int32)


if __name__ == "__main__":
    asyncio.run(main())
