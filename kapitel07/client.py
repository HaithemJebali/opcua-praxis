"""Kapitel 7: Ereignisse der Station abonnieren."""
import asyncio

from asyncua import Client, ua

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


class Empfaenger:
    def __init__(self):
        self.ereignisse = []

    def event_notification(self, event):
        self.ereignisse.append(event)
        print(f"{event.SourceName} Schwere {event.Severity}: {event.Message.Text}"
              f" | Gewicht={event.Gewicht} Flasche={event.Flasche}")


class Zaehler:
    def __init__(self):
        self.ereignisse = []

    def event_notification(self, event):
        self.ereignisse.append(event)


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        typ = await client.nodes.base_event_type.get_child_from_string(f"{ns}:FlascheAussortiertEventType")
        print("Felder:", [(await f.read_browse_name()).Name for f in await typ.get_properties()])

        empfaenger = Empfaenger()
        abo = await client.create_subscription(100, empfaenger)
        await abo.subscribe_events(station.nodeid, [typ.nodeid])

        am_server = Zaehler()
        abo2 = await client.create_subscription(100, am_server)
        await abo2.subscribe_events()      # Voreinstellung: Server-Objekt, BaseEventType

        await asyncio.sleep(6)
        await abo.delete()
        await abo2.delete()
        print("Am Server-Objekt empfangen:", len(am_server.ereignisse))
        e = empfaenger.ereignisse[0]
        print("Standardfelder des ersten Ereignisses:")
        for feld in ("EventId", "EventType", "SourceNode", "SourceName", "Time", "ReceiveTime", "Severity"):
            wert = getattr(e, feld)
            if feld == "EventId":
                wert = f"{len(wert)} Bytes"
            print(f"  {feld}: {wert}")
        print("Empfangen:", len(empfaenger.ereignisse))
        print("Alle außerhalb der Toleranz:", all(abs(e.Gewicht - 500.0) > 5.0 for e in empfaenger.ereignisse))


if __name__ == "__main__":
    asyncio.run(main())
