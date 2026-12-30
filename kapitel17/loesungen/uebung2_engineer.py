"""Kapitel 17, Übung 2: als engineer Stueck schreiben."""
import asyncio
import os
import sys

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyBasic256Sha256

HIER = os.path.dirname(os.path.abspath(__file__))
PKI = os.path.join(HIER, "..", "..", "kapitel13", "pki")


async def main(url, passwort):
    client = Client(url)
    client.application_uri = "urn:beispiel:leitstand"
    await client.set_security(SecurityPolicyBasic256Sha256, certificate=f"{PKI}/leitstand.der",
                              private_key=f"{PKI}/leitstand.pem", mode=ua.MessageSecurityMode.SignAndEncrypt)
    client.set_user("engineer")
    client.set_password(passwort)
    async with client:
        ns = await client.get_namespace_index("urn:beispiel:abfuellstation")
        stueck = client.get_node(ua.NodeId("Abfuellstation.Stueck", ns))
        print("Vorher:", await stueck.read_value())
        try:
            await stueck.write_attribute(ua.AttributeIds.Value, ua.DataValue(ua.Variant(100, ua.VariantType.Int16)))
            print("Engineer Stueck schreiben: Good")
        except ua.UaStatusCodeError as e:
            print("Engineer Stueck schreiben:", ua.StatusCode(e.code).name)
        print("Sofort danach:", await stueck.read_value())
        await asyncio.sleep(1)
        print("Eine Sekunde später:", await stueck.read_value())


asyncio.run(main(sys.argv[1], sys.argv[2]))
