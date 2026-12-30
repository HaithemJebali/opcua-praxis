"""Kapitel 11: Historie lesen – Rohwerte, Ereignisse, Aggregate."""
import asyncio
from datetime import UTC, datetime, timedelta

from asyncua import Client, ua

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        gewicht = await station.get_child_from_string(f"{ns}:Gewicht")
        stueck = await station.get_child_from_string(f"{ns}:Stueck")

        historizing = await gewicht.read_attribute(ua.AttributeIds.Historizing)
        zugriff = await gewicht.read_attribute(ua.AttributeIds.AccessLevel)
        bits = ua.AccessLevel
        print("Historizing:", historizing.Value.Value,
              "| AccessLevel HistoryRead:", bool(zugriff.Value.Value & (1 << bits.HistoryRead)))
        notifier = await station.read_attribute(ua.AttributeIds.EventNotifier)
        print("EventNotifier der Station:", notifier.Value.Value)

        jetzt = datetime.now(UTC)
        werte = await gewicht.read_raw_history(jetzt - timedelta(seconds=2), jetzt)
        print(f"Gewicht, letzte 2 s: {len(werte)} Werte")
        for dv in werte[:3]:
            print(f"  {dv.SourceTimestamp:%H:%M:%S.%f} {dv.Value.Value} {dv.StatusCode.name}")

        letzte = await gewicht.read_raw_history(None, jetzt, numvalues=5)
        print("Gewicht, 5 Werte bis jetzt:", [dv.Value.Value for dv in letzte])

        alle = await stueck.read_raw_history(jetzt - timedelta(hours=1), jetzt)
        print(f"Stueck, letzte Stunde: {len(alle)} Werte, ältester {alle[0].Value.Value}, neuester {alle[-1].Value.Value}")

        typ = await client.nodes.base_event_type.get_child_from_string(f"{ns}:FlascheAussortiertEventType")
        ereignisse = await station.read_event_history(jetzt - timedelta(seconds=3), jetzt, evtypes=[typ.nodeid])
        print(f"Ereignisse, letzte 3 s: {len(ereignisse)}")
        for e in ereignisse[:2]:
            print(f"  {e.Message.Text} (Gewicht {e.Gewicht})")

        # Aggregat: Mittelwert je Sekunde
        details = ua.ReadProcessedDetails(
            StartTime=jetzt - timedelta(seconds=3), EndTime=jetzt, ProcessingInterval=1000.0,
            AggregateType=[ua.NodeId(ua.ObjectIds.AggregateFunction_Average)])
        anfrage = ua.HistoryReadParameters(
            HistoryReadDetails=details, TimestampsToReturn=ua.TimestampsToReturn.Both,
            NodesToRead=[ua.HistoryReadValueId(NodeId=gewicht.nodeid)])
        try:
            ergebnis = await client.uaclient.history_read(anfrage)
            print("Mittelwert je Sekunde:", ergebnis[0].StatusCode.name)
        except ua.UaStatusCodeError as e:
            print("Mittelwert je Sekunde:", ua.StatusCode(e.code).name)


if __name__ == "__main__":
    asyncio.run(main())
