"""Kapitel 15, Übungen 1 und 2: Veröffentlichungsintervall wählbar, zweites DataSet.

python3 publisher_uebungen.py [--intervall MS] [--zwei-writer]
"""
import asyncio
import sys

from asyncua import Server, pubsub, ua

URL_UDP = "opc.udp://239.0.0.1:4850"
NS_URI = "urn:beispiel:abfuellstation"
INTERVALL = int(sys.argv[sys.argv.index("--intervall") + 1]) if "--intervall" in sys.argv else 500


async def main():
    server = Server()
    await server.init()
    server.set_endpoint("opc.tcp://0.0.0.0:4840/abfuellstation/")
    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object_with_id(ua.NodeId("Abfuellstation", ns),
                                                            ua.QualifiedName("Abfuellstation", ns))

    async def var(name, wert, typ):
        return await station.add_variable_with_id(ua.NodeId(f"Abfuellstation.{name}", ns),
                                                  ua.QualifiedName(name, ns), ua.Variant(wert, typ))

    stueck = await var("Stueck", 0, ua.VariantType.Int32)
    gewicht = await var("Gewicht", 0.0, ua.VariantType.Double)
    laeuft = await var("Laeuft", True, ua.VariantType.Boolean)
    soll = await var("Sollgewicht", 500.0, ua.VariantType.Double)

    ps = await server.get_pubsub()
    async with server:
        felder = [pubsub.TargetVariable("Stueck", stueck.nodeid), pubsub.TargetVariable("Gewicht", gewicht.nodeid),
                  pubsub.TargetVariable("Laeuft", laeuft.nodeid)]
        datensaetze = [await pubsub.PublishedDataItems.Create("Abfuelldaten", server, felder)]
        writer = [pubsub.DataSetWriter.new_uadp(name="Abfuelldaten-Writer", dataset_writer_id=ua.UInt32(1),
                                                dataset_name="Abfuelldaten", datavalue=False)]
        if "--zwei-writer" in sys.argv:                                     # Übung 2
            datensaetze.append(await pubsub.PublishedDataItems.Create(
                "Solldaten", server, [pubsub.TargetVariable("Sollgewicht", soll.nodeid)]))
            writer.append(pubsub.DataSetWriter.new_uadp(name="Solldaten-Writer", dataset_writer_id=ua.UInt32(2),
                                                        dataset_name="Solldaten", datavalue=False))
        verbindung = pubsub.PubSubConnection.udp_uadp(
            "Abfuellstation UDP", ua.UInt16(10), pubsub.UdpSettings(Url=URL_UDP),
            writer_groups=[pubsub.WriterGroup.new_uadp(name="Messwerte", writer_group_id=ua.UInt32(100),
                                                       publishing_interval=INTERVALL, writer=writer)])
        await ps.add_connection(verbindung)
        for d in datensaetze:
            await ps.add_published_dataset(d)
        await ps.start()
        n = 0
        while True:
            await asyncio.sleep(0.5)
            n += 1
            await stueck.write_value(n, ua.VariantType.Int32)
            await gewicht.write_value(495.0 + n % 10, ua.VariantType.Double)
            await soll.write_value(500.0 + n % 3, ua.VariantType.Double)


asyncio.run(main())
