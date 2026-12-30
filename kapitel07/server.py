"""Kapitel 7: Ereignisse – die Station meldet aussortierte Flaschen."""
import asyncio
import logging
import random

from asyncua import Server, ua

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
SOLL, TOLERANZ = 500.0, 5.0


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)

    # Eigener Ereignistyp mit zwei zusätzlichen Feldern
    aussortiert_typ = await server.create_custom_event_type(
        ns, "FlascheAussortiertEventType", ua.NodeIds.BaseEventType,
        [("Gewicht", ua.VariantType.Double), ("Flasche", ua.VariantType.Int32)])

    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    # Die Station ist Quelle von Ereignissen und kann abonniert werden
    await station.write_attribute(ua.AttributeIds.EventNotifier,
                                  ua.DataValue(ua.Variant(1, ua.VariantType.Byte)))

    generator = await server.get_event_generator(aussortiert_typ.nodeid, station.nodeid)
    rnd = random.Random(7)
    flasche = 0
    async with server:
        while True:
            await asyncio.sleep(0.5)
            flasche += 1
            gewicht = round(rnd.gauss(SOLL, 5.0), 1)
            if abs(gewicht - SOLL) > TOLERANZ:
                generator.event.Message = ua.LocalizedText(f"Flasche {flasche} aussortiert: {gewicht} g")
                generator.event.Severity = 500
                generator.event.Gewicht = gewicht
                generator.event.Flasche = flasche
                await generator.trigger()


if __name__ == "__main__":
    asyncio.run(main())
