"""Kapitel 7, Übungen 1, 2 und 4: zweiter Ereignistyp, gestaffelte Severity.

AuftragFertigEventType meldet nach je 20 Flaschen die Zahl aller Flaschen (Anzahl)
und, als Antwort auf Übung 4, wie viele davon seit der letzten Meldung aussortiert wurden.
"""
import asyncio
import random

from asyncua import Server, ua

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
SOLL, TOLERANZ = 500.0, 5.0


def severity(abweichung):
    return 300 if abweichung <= 10.0 else 700


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)
    aussortiert_typ = await server.create_custom_event_type(
        ns, "FlascheAussortiertEventType", ua.NodeIds.BaseEventType,
        [("Gewicht", ua.VariantType.Double), ("Flasche", ua.VariantType.Int32)])
    fertig_typ = await server.create_custom_event_type(
        ns, "AuftragFertigEventType", ua.NodeIds.BaseEventType,
        [("Anzahl", ua.VariantType.Int32), ("Aussortiert", ua.VariantType.Int32)])
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    await station.write_attribute(ua.AttributeIds.EventNotifier, ua.DataValue(ua.Variant(1, ua.VariantType.Byte)))
    aussortiert = await server.get_event_generator(aussortiert_typ.nodeid, station.nodeid)
    fertig = await server.get_event_generator(fertig_typ.nodeid, station.nodeid)
    rnd = random.Random(7)
    flasche = seit_meldung = 0
    async with server:
        while True:
            await asyncio.sleep(0.5)
            flasche += 1
            gewicht = round(rnd.gauss(SOLL, 5.0), 1)
            abweichung = abs(gewicht - SOLL)
            if abweichung > TOLERANZ:
                seit_meldung += 1
                aussortiert.event.Message = ua.LocalizedText(f"Flasche {flasche} aussortiert: {gewicht} g")
                aussortiert.event.Severity = severity(abweichung)
                aussortiert.event.Gewicht = gewicht
                aussortiert.event.Flasche = flasche
                await aussortiert.trigger()
            if flasche % 20 == 0:
                fertig.event.Message = ua.LocalizedText(f"{flasche} Flaschen abgefüllt")
                fertig.event.Severity = 100
                fertig.event.Anzahl = flasche
                fertig.event.Aussortiert = seit_meldung
                seit_meldung = 0
                await fertig.trigger()


if __name__ == "__main__":
    asyncio.run(main())
