"""Kapitel 2, Übung 4: Endpunkte eines Servers ausgeben."""
import asyncio
import sys

from asyncua import Client


async def main(url):
    for ep in await Client(url).connect_and_get_server_endpoints():
        anmeldung = [t.TokenType.name for t in ep.UserIdentityTokens]
        print(ep.EndpointUrl, ep.SecurityMode.name, anmeldung)


asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "opc.tcp://localhost:4840/abfuellstation/"))
