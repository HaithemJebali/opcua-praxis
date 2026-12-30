import asyncio
from asyncua import Client
async def main():
    c = Client("opc.tcp://localhost:4840/abfuellstation/")
    for e in await c.connect_and_get_server_endpoints():
        print(e.EndpointUrl, e.SecurityMode.name, e.SecurityPolicyUri.split('#')[-1], [t.TokenType.name for t in e.UserIdentityTokens])
asyncio.run(main())
