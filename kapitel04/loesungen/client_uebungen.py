"""Kapitel 4, Übungen 2 und 3: Chargengewicht und Rohwert lesen."""
import asyncio

from asyncua import Client, ua


async def main():
    async with Client("opc.tcp://localhost:4840/abfuellstation/") as client:
        ns = await client.get_namespace_index("http://example.org/abfuellstation")
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        charge = await station.get_child_from_string(f"{ns}:Chargengewicht")
        typ = await client.get_node(await charge.read_type_definition()).read_browse_name()
        einheit = await (await charge.get_child_from_string("0:EngineeringUnits")).read_value()
        print("Chargengewicht: Typ", typ.Name, "| Einheit", einheit.DisplayName.Text, f"(UnitId {einheit.UnitId})")

        roh = await station.get_child_from_string(f"{ns}:Rohwert")
        dv = await roh.read_data_value(raise_on_bad_status=False)
        print("Rohwert:", dv.Value.Value if dv.Value else None, "| Status:", dv.StatusCode.name,
              "| schlecht:", dv.StatusCode.is_bad())
        try:
            await roh.read_value()
        except ua.UaStatusCodeError as e:
            print("Ohne raise_on_bad_status=False:", type(e).__name__)


asyncio.run(main())
