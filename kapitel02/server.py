import asyncio
from asyncua import Server, ua


async def main():
    server = Server()
    await server.init()
    server.set_endpoint("opc.tcp://0.0.0.0:4840/abfuellstation/")
    ns = await server.register_namespace("http://example.org/abfuellstation")
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    stueck = await station.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32)
    async with server:
        print("Server läuft. Beenden mit Strg+C.")
        while True:
            await asyncio.sleep(1)
            await stueck.write_value(await stueck.read_value() + 1, ua.VariantType.Int32)


if __name__ == "__main__":
    asyncio.run(main())
