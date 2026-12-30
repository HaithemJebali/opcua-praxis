"""Kapitel 10: ein Messwert, der sich alle 100 ms ändert."""
import asyncio
import logging

from asyncua import Server, ua

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


def gewicht(schritt):
    """Sägezahn: steigt alle 100 ms um 0,2 g von 495,0 bis 504,8 und beginnt dann von vorn."""
    return round(495.0 + 0.2 * (schritt % 50), 1)


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    g = await station.add_variable(ns, "Gewicht", gewicht(0), varianttype=ua.VariantType.Double)
    laeuft = await station.add_variable(ns, "Laeuft", True, varianttype=ua.VariantType.Boolean)
    schritt = 0
    async with server:
        while True:
            await asyncio.sleep(0.1)
            schritt += 1
            await g.write_value(gewicht(schritt), ua.VariantType.Double)
            if schritt % 30 == 0:                 # alle drei Sekunden umschalten
                await laeuft.write_value(not await laeuft.read_value(), ua.VariantType.Boolean)


if __name__ == "__main__":
    asyncio.run(main())
