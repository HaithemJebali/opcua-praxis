"""Kapitel 8: Strukturen lesen und schreiben."""
import asyncio

from asyncua import Client, ua

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        var = await station.get_child_from_string(f"{ns}:Rezept")

        # Ohne Typbeschreibung kennt der Client die Struktur nicht
        roh = await var.read_value()
        print("Ohne Definitionen:", type(roh).__name__)

        typen = await client.load_data_type_definitions()
        print("Geladene Typen:", sorted(typen))
        rezept = await var.read_value()
        print("Mit Definitionen:", rezept)

        rezept.Sollgewicht = 330.0
        rezept.Name = "Apfelsaft 0,33 l"
        rezept.Bemerkung = "Sommeraktion"
        await var.write_value(rezept, ua.VariantType.ExtensionObject)
        print("Zurückgelesen:", await var.read_value())

        art = await station.get_child_from_string(f"{ns}:Betriebsart")
        print("Betriebsart:", await art.read_value(), "| Datentyp-Wert:", int(await art.read_value()))
        await art.write_value(ua.Betriebsart.Automatik, ua.VariantType.Int32)
        print("Betriebsart jetzt:", ua.Betriebsart(await art.read_value()).name)


if __name__ == "__main__":
    asyncio.run(main())
