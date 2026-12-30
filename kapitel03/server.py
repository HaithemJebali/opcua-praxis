"""Kapitel 3: Server mit einem kleinen Adressraum für die Abfüllstation."""
import asyncio
from asyncua import Server, ua

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"


async def aufbauen(server):
    ns = await server.register_namespace("http://example.org/abfuellstation")
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    band = await station.add_object(ns, "Band")
    await band.add_variable(ns, "Laeuft", False, varianttype=ua.VariantType.Boolean)
    waage = await station.add_object(ns, "Waage")
    await waage.add_variable(ns, "Gewicht", 0.0, varianttype=ua.VariantType.Double)
    await station.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32)
    # eine Variable mit sprechender String-NodeId
    await station.add_variable_with_id(ua.NodeId("Abfuellstation.Charge", ns),
                                       ua.QualifiedName("Charge", ns),
                                       ua.Variant("C-0001", ua.VariantType.String))
    return ns


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    await aufbauen(server)
    async with server:
        while True:
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
