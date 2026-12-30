"""Kapitel 15, Übung 2: Subscriber mit einem zweiten Reader für DataSetWriter 2 (Sollgewicht)."""
import asyncio
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from asyncua import Server, pubsub, ua  # noqa: E402

from subscriber import metadaten  # noqa: E402

URL_UDP = "opc.udp://239.0.0.1:4850"


async def main():
    server = Server()
    await server.init()
    server.set_endpoint("opc.tcp://0.0.0.0:4841/leitstand/")
    ns = await server.register_namespace("urn:beispiel:leitstand")
    kopie = await server.nodes.objects.add_object(ns, "Abfuellstation")
    ziele = {
        "Stueck": await kopie.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32),
        "Gewicht": await kopie.add_variable(ns, "Gewicht", 0.0, varianttype=ua.VariantType.Double),
        "Laeuft": await kopie.add_variable(ns, "Laeuft", False, varianttype=ua.VariantType.Boolean),
    }
    soll = await kopie.add_variable(ns, "Sollgewicht", 0.0, varianttype=ua.VariantType.Double)

    meta1 = metadaten()
    leser1 = pubsub.DataSetReader.new(
        ua.Variant(ua.UInt16(10), ua.VariantType.UInt16), ua.UInt16(100), ua.UInt16(1), meta1,
        name="Abfuelldaten-Reader", enabled=True,
        subscribed=pubsub.SubScribedTargetVariables(
            server, [pubsub.FieldTargets.createTarget(meta1.get_field(n), k.nodeid) for n, k in ziele.items()]))
    meta2 = pubsub.DataSetMeta.Create("Solldaten")
    meta2.add_scalar("Sollgewicht", ua.VariantType.Double)
    leser2 = pubsub.DataSetReader.new(
        ua.Variant(ua.UInt16(10), ua.VariantType.UInt16), ua.UInt16(100), ua.UInt16(2), meta2,
        name="Solldaten-Reader", enabled=True,
        subscribed=pubsub.SubScribedTargetVariables(
            server, [pubsub.FieldTargets.createTarget(meta2.get_field("Sollgewicht"), soll.nodeid)]))
    verbindung = pubsub.PubSubConnection.udp_uadp(
        "Leitstand UDP", ua.UInt16(20), pubsub.UdpSettings(Url=URL_UDP),
        reader_groups=[pubsub.ReaderGroup.new(name="Empfang", enable=True, reader=[leser1, leser2])])
    ps = await server.get_pubsub()
    async with server:
        await ps.add_connection(verbindung)
        await ps.start()
        paare = []
        ende = time.monotonic() + 5
        while time.monotonic() < ende:
            await asyncio.sleep(0.5)
            paare.append((await ziele["Stueck"].read_value(), await soll.read_value()))
        print("Stueck und Sollgewicht:", paare[-4:])


asyncio.run(main())
