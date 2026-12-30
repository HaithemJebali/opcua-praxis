"""Kapitel 2, Übungen 1 und 2: Server mit zweiter Variable, Port als Argument."""
import asyncio
import sys

from asyncua import Server, ua

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4840


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(f"opc.tcp://0.0.0.0:{PORT}/abfuellstation/")
    ns = await server.register_namespace("http://example.org/abfuellstation")
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    stueck = await station.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32)
    await station.add_variable(ns, "Gewicht", 0.0, varianttype=ua.VariantType.Double)
    async with server:
        while True:
            await asyncio.sleep(1)
            await stueck.write_value(await stueck.read_value() + 1, ua.VariantType.Int32)


asyncio.run(main())
