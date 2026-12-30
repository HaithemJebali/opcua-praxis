"""Kapitel 6, Übungen 1 und 2: ZaehlerZuruecksetzen, AuftragLaden nur im Stillstand."""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from asyncua import Server, ua, uamethod  # noqa: E402

import server as kap6  # noqa: E402
from server import NS_URI, URL, argument, starten, stoppen, zustand  # noqa: E402

zustand["stueck"] = 0


@uamethod
def zaehler_zuruecksetzen(parent):
    alt = zustand["stueck"]
    zustand["stueck"] = 0
    return ua.Variant(alt, ua.VariantType.Int32)


def auftrag_laden(parent, sollgewicht, anzahl):
    if zustand["laeuft"]:
        return ua.CallMethodResult(StatusCode=ua.StatusCode(ua.StatusCodes.BadInvalidState))
    return kap6.auftrag_laden(parent, sollgewicht, anzahl)


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    stueck = await station.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32)
    await station.add_method(ns, "Starten", starten, [], [])
    await station.add_method(ns, "Stoppen", stoppen, [], [])
    await station.add_method(
        ns, "AuftragLaden", auftrag_laden,
        [argument("Sollgewicht", ua.ObjectIds.Double, "Sollgewicht je Flasche in g"),
         argument("Anzahl", ua.ObjectIds.Int32, "Anzahl Flaschen")],
        [argument("Dauer", ua.ObjectIds.UInt32, "geschätzte Dauer in s")])
    await station.add_method(ns, "ZaehlerZuruecksetzen", zaehler_zuruecksetzen, [],
                             [argument("AlterStand", ua.ObjectIds.Int32, "Zählerstand vor dem Zurücksetzen")])
    async with server:
        while True:
            await asyncio.sleep(0.2)
            if zustand["laeuft"]:
                zustand["stueck"] += 1
            await stueck.write_value(zustand["stueck"], ua.VariantType.Int32)


asyncio.run(main())
