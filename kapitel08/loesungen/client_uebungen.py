"""Kapitel 8, Übungen 1, 3 und 4: Störung, Rezept und Betriebsart lesen, 7 schreiben."""
import asyncio
import sys

from asyncua import Client, ua


async def main():
    async with Client("opc.tcp://localhost:4840/abfuellstation/") as client:
        await client.load_data_type_definitions()
        ns = await client.get_namespace_index("urn:beispiel:abfuellstation")
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        print("Kinder:", [(await k.read_browse_name()).Name for k in await station.get_children()])
        print("LetzteStoerung:", await (await station.get_child_from_string(f"{ns}:LetzteStoerung")).read_value())
        print("Rezept:", await (await station.get_child_from_string(f"{ns}:Rezept")).read_value())
        if "--sieben" in sys.argv:
            art = await station.get_child_from_string(f"{ns}:Betriebsart")
            try:
                await art.write_value(7, ua.VariantType.Int32)
                print("Betriebsart 7 schreiben: Good")
            except ua.UaStatusCodeError as e:
                print("Betriebsart 7 schreiben:", ua.StatusCode(e.code).name)
            wert = await art.read_value()
            print("Betriebsart gelesen:", repr(wert))
            definition = await client.get_node(await art.read_data_type()).read_data_type_definition()
            gueltig = {f.Value: f.Name for f in definition.Fields}
            print("Gültig:", gueltig, "->", gueltig.get(int(wert), "unbekannter Wert"))


asyncio.run(main())
