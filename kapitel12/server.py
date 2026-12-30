"""Kapitel 12: ein Zähler, der alle 100 ms um eins steigt."""
import asyncio
import logging
import sys

from asyncua import Server, ua

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
START = int(sys.argv[1]) if len(sys.argv) > 1 else 0


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object_with_id(ua.NodeId("Abfuellstation", ns), ua.QualifiedName("Abfuellstation", ns))
    stueck = await station.add_variable_with_id(ua.NodeId("Abfuellstation.Stueck", ns), ua.QualifiedName("Stueck", ns),
                                        ua.Variant(START, ua.VariantType.Int32))
    async with server:
        n = START
        while True:
            await asyncio.sleep(0.1)
            n += 1
            await stueck.write_value(n, ua.VariantType.Int32)


if __name__ == "__main__":
    asyncio.run(main())
