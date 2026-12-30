"""Kapitel 17: die SPS-Abfüllstation über das OPC-UA-Plugin der OpenPLC Runtime bedienen."""
import asyncio
import os
import sys

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyBasic256Sha256

URL = sys.argv[1]                          # Netzwerkadresse der Runtime, nicht localhost
PASSWORT = sys.argv[2]                     # Passwort des Benutzers bediener
NS_URI = "urn:beispiel:abfuellstation"
PKI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kapitel13", "pki")


async def endpunkte():
    for ep in await Client(URL).connect_and_get_server_endpoints():
        politik = ep.SecurityPolicyUri.rsplit("#", 1)[-1]
        tokens = [t.TokenType.name for t in ep.UserIdentityTokens]
        print(f"  {politik:15} {ep.SecurityMode.name:15} {tokens}")


async def schreiben(knoten, wert, typ):
    await knoten.write_attribute(ua.AttributeIds.Value, ua.DataValue(ua.Variant(wert, typ)))


async def tippen(knoten):
    """Einen Taster drücken und wieder loslassen."""
    await schreiben(knoten, True, ua.VariantType.Boolean)
    await asyncio.sleep(0.5)
    await schreiben(knoten, False, ua.VariantType.Boolean)
    await asyncio.sleep(0.5)


async def knoten(client):
    ns = await client.get_namespace_index(NS_URI)
    return {n: client.get_node(ua.NodeId(f"Abfuellstation.{n}", ns)) for n in ("Cmd_Start", "Cmd_Stopp", "Q1_Band", "Stueck")}


async def zustand(k):
    return f"Q1_Band={await k['Q1_Band'].read_value()} Stueck={await k['Stueck'].read_value()}"


async def main():
    print("Endpunkte:")
    await endpunkte()

    async with Client(URL) as client:                         # anonym, ohne Sicherheit
        k = await knoten(client)
        typen = {n: ua.VariantType((await v.read_data_type()).Identifier).name for n, v in k.items()}
        print("Datentypen:", typen)
        print("Anonym:", await zustand(k))
        try:
            await schreiben(k["Cmd_Start"], True, ua.VariantType.Boolean)
            print("Anonym Cmd_Start schreiben: Good")
        except ua.UaStatusCodeError as e:
            print("Anonym Cmd_Start schreiben:", ua.StatusCode(e.code).name)

    client = Client(URL)
    client.application_uri = "urn:beispiel:leitstand"
    await client.set_security(SecurityPolicyBasic256Sha256, certificate=f"{PKI}/leitstand.der",
                              private_key=f"{PKI}/leitstand.pem", mode=ua.MessageSecurityMode.SignAndEncrypt)
    client.set_user("bediener")
    client.set_password(PASSWORT)
    async with client:
        k = await knoten(client)
        await tippen(k["Cmd_Stopp"])
        print("Nach Stopp:", await zustand(k))
        await tippen(k["Cmd_Start"])
        print("Nach Start:", await zustand(k))
        await tippen(k["Cmd_Start"])
        print("Nach zweitem Start:", await zustand(k))
        try:
            await schreiben(k["Stueck"], 0, ua.VariantType.Int16)
            print("Bediener Stueck schreiben: Good")
        except ua.UaStatusCodeError as e:
            print("Bediener Stueck schreiben:", ua.StatusCode(e.code).name)
        await tippen(k["Cmd_Stopp"])
        print("Nach Stopp:", await zustand(k))


if __name__ == "__main__":
    asyncio.run(main())
