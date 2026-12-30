import asyncio
from asyncua import Client


async def main():
    async with Client("opc.tcp://localhost:4840/abfuellstation/") as client:
        stueck = await client.nodes.objects.get_child_from_string("2:Abfuellstation/2:Stueck")
        for _ in range(3):
            print("Stück:", await stueck.read_value())
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
