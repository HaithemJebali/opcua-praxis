"""Kapitel 4: Werte mit Status und Zeitstempel lesen, Sollwert schreiben."""
import asyncio
from asyncua import Client, ua

URL = "opc.tcp://localhost:4840/abfuellstation/"


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index("http://example.org/abfuellstation")
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")

        # 1. DataValue: Wert, Status, Zeitstempel
        roh = await station.get_child_from_string(f"{ns}:Rohwert")
        dv = await roh.read_data_value(raise_on_bad_status=False)
        print("Rohwert:", dv.Value.Value, dv.Value.VariantType.name)
        print("  Status:", dv.StatusCode.name, "| gut:", dv.StatusCode.is_good(),
              "| unsicher:", dv.StatusCode.is_uncertain())
        print("  SourceTimestamp:", dv.SourceTimestamp.isoformat())
        print("  ServerTimestamp vorhanden:", dv.ServerTimestamp is not None)

        # 2. Feld
        feld = await station.get_child_from_string(f"{ns}:LetzteGewichte")
        print("LetzteGewichte:", await feld.read_value())
        print("  ValueRank:", await feld.read_value_rank())

        # 3. Analogwert mit Messbereich und Einheit
        gewicht = await station.get_child_from_string(f"{ns}:Gewicht")
        typ = await client.get_node(await gewicht.read_type_definition()).read_browse_name()
        bereich = await (await gewicht.get_child_from_string("0:EURange")).read_value()
        einheit = await (await gewicht.get_child_from_string("0:EngineeringUnits")).read_value()
        print("Gewicht: Typ", typ.Name, "| Bereich", bereich.Low, "bis", bereich.High,
              "| Einheit", einheit.DisplayName.Text, f"(UnitId {einheit.UnitId})")

        # 4. Schreiben
        soll = await station.get_child_from_string(f"{ns}:Sollgewicht")
        await soll.write_value(330.0, ua.VariantType.Double)
        print("Sollgewicht jetzt:", await soll.read_value())
        for beschreibung, knoten, wert, typ in [
            ("Sollgewicht als Float", soll, 330.0, ua.VariantType.Float),
            ("Sollgewicht als Text", soll, "330", ua.VariantType.String),
            ("Gewicht (nur lesbar)", gewicht, 1.0, ua.VariantType.Double),
        ]:
            try:
                await knoten.write_value(wert, typ)
                print(f"{beschreibung}: geschrieben")
            except ua.UaStatusCodeError as fehler:
                print(f"{beschreibung}: {type(fehler).__name__}")


if __name__ == "__main__":
    asyncio.run(main())
