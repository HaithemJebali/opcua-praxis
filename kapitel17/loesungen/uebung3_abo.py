"""Kapitel 17, Übung 3: Q1_Band und Stueck abonnieren und dabei bedienen."""
import asyncio
import os
import sys

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyBasic256Sha256

HIER = os.path.dirname(os.path.abspath(__file__))
PKI = os.path.join(HIER, "..", "..", "kapitel13", "pki")


class Melder:
    def __init__(self, namen):
        self.namen = namen

    def datachange_notification(self, node, wert, daten):
        print(f"  {self.namen[node.nodeid.Identifier]} = {wert}")


async def tippen(knoten):
    for w in (True, False):
        await knoten.write_attribute(ua.AttributeIds.Value, ua.DataValue(ua.Variant(w, ua.VariantType.Boolean)))
        await asyncio.sleep(0.5)


async def main(url, passwort):
    client = Client(url)
    client.application_uri = "urn:beispiel:leitstand"
    await client.set_security(SecurityPolicyBasic256Sha256, certificate=f"{PKI}/leitstand.der",
                              private_key=f"{PKI}/leitstand.pem", mode=ua.MessageSecurityMode.SignAndEncrypt)
    client.set_user("bediener")
    client.set_password(passwort)
    async with client:
        ns = await client.get_namespace_index("urn:beispiel:abfuellstation")
        k = {n: client.get_node(ua.NodeId(f"Abfuellstation.{n}", ns)) for n in ("Cmd_Start", "Cmd_Stopp", "Q1_Band", "Stueck")}
        namen = {f"Abfuellstation.{n}": n for n in k}
        abo = await client.create_subscription(100, Melder(namen))
        await abo.subscribe_data_change_many([k["Q1_Band"], k["Stueck"]])
        await asyncio.sleep(1)
        for name in ("Cmd_Start", "Cmd_Start", "Cmd_Stopp"):
            print(f"{name} gedrückt:")
            await tippen(k[name])
            await asyncio.sleep(0.5)
        await abo.delete()


asyncio.run(main(sys.argv[1], sys.argv[2]))
