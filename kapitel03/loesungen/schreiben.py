"""Kapitel 3, Übung 4: Charge schreiben, Gewicht schreiben versuchen."""
import asyncio

from asyncua import Client, ua


async def main():
    async with Client("opc.tcp://localhost:4840/abfuellstation/") as client:
        ns = await client.get_namespace_index("http://example.org/abfuellstation")
        charge = client.get_node(ua.NodeId("Abfuellstation.Charge", ns))
        await charge.write_value("C-0002", ua.VariantType.String)
        print("Charge jetzt:", await charge.read_value())
        gewicht = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation/{ns}:Waage/{ns}:Gewicht")
        try:
            await gewicht.write_value(500.0, ua.VariantType.Double)
            print("Gewicht schreiben: Good")
        except ua.UaStatusCodeError as e:
            print("Gewicht schreiben:", ua.StatusCode(e.code).name)


asyncio.run(main())
