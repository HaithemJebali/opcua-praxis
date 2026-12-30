"""Kapitel 15: ein Subscriber empfängt die Nachrichten der Abfüllstation."""
import asyncio
import logging
import sys
import time

from asyncua import Server, pubsub, ua

URL_UDP = sys.argv[1] if len(sys.argv) > 1 else "opc.udp://239.0.0.1:4850"
DAUER = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0


def metadaten():
    """Muss zum DataSet des Publishers passen: gleiche Felder, gleiche Reihenfolge, gleiche Typen."""
    meta = pubsub.DataSetMeta.Create("Abfuelldaten")
    meta.add_scalar("Stueck", ua.VariantType.Int32)
    meta.add_scalar("Gewicht", ua.VariantType.Double)
    meta.add_scalar("Laeuft", ua.VariantType.Boolean)
    return meta


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()                               # der Subscriber legt die Werte in seinen Adressraum
    await server.init()
    server.set_endpoint("opc.tcp://0.0.0.0:4841/leitstand/")
    ns = await server.register_namespace("urn:beispiel:leitstand")
    kopie = await server.nodes.objects.add_object(ns, "Abfuellstation")
    ziele = {
        "Stueck": await kopie.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32),
        "Gewicht": await kopie.add_variable(ns, "Gewicht", 0.0, varianttype=ua.VariantType.Double),
        "Laeuft": await kopie.add_variable(ns, "Laeuft", False, varianttype=ua.VariantType.Boolean),
    }
    meta = metadaten()
    targets = [pubsub.FieldTargets.createTarget(meta.get_field(n), k.nodeid) for n, k in ziele.items()]
    leser = pubsub.DataSetReader.new(
        ua.Variant(ua.UInt16(10), ua.VariantType.UInt16), ua.UInt16(100), ua.UInt16(1), meta,
        name="Abfuelldaten-Reader", subscribed=pubsub.SubScribedTargetVariables(server, targets), enabled=True)
    verbindung = pubsub.PubSubConnection.udp_uadp(
        "Leitstand UDP", ua.UInt16(20), pubsub.UdpSettings(Url=URL_UDP),
        reader_groups=[pubsub.ReaderGroup.new(name="Empfang", enable=True, reader=[leser])])

    ps = await server.get_pubsub()
    async with server:
        await ps.add_connection(verbindung)
        await ps.start()
        empfangen = []
        ende = time.monotonic() + DAUER
        letzter = None
        while time.monotonic() < ende:
            await asyncio.sleep(0.1)
            wert = await ziele["Stueck"].read_value()
            if wert != letzter and wert != 0:
                empfangen.append(wert)
                letzter = wert
        g = await ziele["Gewicht"].read_value()
        print(f"Empfangen: {len(empfangen)} Nachrichten, Stueck von {empfangen[0]} bis {empfangen[-1]}, "
              f"zuletzt Gewicht {g}, Laeuft {await ziele['Laeuft'].read_value()}")


if __name__ == "__main__":
    asyncio.run(main())
