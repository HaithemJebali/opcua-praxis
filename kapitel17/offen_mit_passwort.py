"""Kapitel 17: am Endpunkt ohne Sicherheit als Bediener anmelden und schreiben."""
import asyncio
import sys

from asyncua import Client, ua


async def main():
    client = Client(sys.argv[1])
    client.set_user("bediener")
    client.set_password(sys.argv[2])
    async with client:
        ns = await client.get_namespace_index("urn:beispiel:abfuellstation")
        stopp = client.get_node(ua.NodeId("Abfuellstation.Cmd_Stopp", ns))
        try:
            await stopp.write_attribute(ua.AttributeIds.Value, ua.DataValue(ua.Variant(False, ua.VariantType.Boolean)))
            print("Endpunkt ohne Sicherheit, Bediener schreibt Cmd_Stopp: Good")
        except ua.UaStatusCodeError as e:
            print("Endpunkt ohne Sicherheit, Bediener schreibt Cmd_Stopp:", ua.StatusCode(e.code).name)


asyncio.run(main())
