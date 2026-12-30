"""Kapitel 15: die Abfüllstation veröffentlicht Messwerte per PubSub (UADP über UDP)."""
import asyncio
import logging
import sys

from asyncua import Server, pubsub, ua

URL_UDP = sys.argv[1] if len(sys.argv) > 1 else "opc.udp://239.0.0.1:4850"
NS_URI = "urn:beispiel:abfuellstation"
PUBLISHER_ID = ua.UInt16(10)
WRITER_GROUP_ID = ua.UInt32(100)
DATASET_WRITER_ID = ua.UInt32(1)
DATASET = "Abfuelldaten"


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint("opc.tcp://0.0.0.0:4840/abfuellstation/")
    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object_with_id(
        ua.NodeId("Abfuellstation", ns), ua.QualifiedName("Abfuellstation", ns))
    stueck = await station.add_variable_with_id(
        ua.NodeId("Abfuellstation.Stueck", ns), ua.QualifiedName("Stueck", ns), ua.Variant(0, ua.VariantType.Int32))
    gewicht = await station.add_variable_with_id(
        ua.NodeId("Abfuellstation.Gewicht", ns), ua.QualifiedName("Gewicht", ns), ua.Variant(0.0, ua.VariantType.Double))
    laeuft = await station.add_variable_with_id(
        ua.NodeId("Abfuellstation.Laeuft", ns), ua.QualifiedName("Laeuft", ns), ua.Variant(True, ua.VariantType.Boolean))

    ps = await server.get_pubsub()
    async with server:
        # Der PublishedDataSet: welche Variablen gehören zur Nachricht
        felder = [pubsub.TargetVariable("Stueck", stueck.nodeid),
                  pubsub.TargetVariable("Gewicht", gewicht.nodeid),
                  pubsub.TargetVariable("Laeuft", laeuft.nodeid)]
        pds = await pubsub.PublishedDataItems.Create(DATASET, server, felder)
        # Verbindung, WriterGroup und DataSetWriter: wohin, wie oft, mit welchen Kennungen
        verbindung = pubsub.PubSubConnection.udp_uadp(
            "Abfuellstation UDP", PUBLISHER_ID, pubsub.UdpSettings(Url=URL_UDP),
            writer_groups=[pubsub.WriterGroup.new_uadp(
                name="Messwerte", writer_group_id=WRITER_GROUP_ID, publishing_interval=500,
                writer=[pubsub.DataSetWriter.new_uadp(
                    name="Abfuelldaten-Writer", dataset_writer_id=DATASET_WRITER_ID,
                    dataset_name=DATASET, datavalue=False)])])
        await ps.add_connection(verbindung)
        await ps.add_published_dataset(pds)
        await ps.start()
        n = 0
        while True:
            await asyncio.sleep(0.5)
            n += 1
            await stueck.write_value(n, ua.VariantType.Int32)
            await gewicht.write_value(495.0 + n % 10, ua.VariantType.Double)


if __name__ == "__main__":
    asyncio.run(main())
