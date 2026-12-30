"""Kapitel 4, Übung 4: Sollgewicht abfragen und schreiben, Fehler verständlich melden."""
import asyncio
import sys

from asyncua import Client, ua


async def setzen(knoten, eingabe):
    try:
        wert = float(eingabe.replace(",", "."))
    except ValueError:
        wert = eingabe  # bleibt Text: der Server soll entscheiden
    typ = ua.VariantType.Double if isinstance(wert, float) else ua.VariantType.String
    try:
        await knoten.write_value(wert, typ)
        print(f"{eingabe!r}: Sollgewicht ist jetzt {await knoten.read_value()} g")
    except ua.uaerrors.BadTypeMismatch:
        print(f"{eingabe!r}: Bitte eine Zahl in Gramm eingeben.")
    except ua.uaerrors.BadNotWritable:
        print(f"{eingabe!r}: Dieser Wert darf nicht geändert werden.")


async def main(eingaben):
    async with Client("opc.tcp://localhost:4840/abfuellstation/") as client:
        ns = await client.get_namespace_index("http://example.org/abfuellstation")
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        soll = await station.get_child_from_string(f"{ns}:Sollgewicht")
        gewicht = await station.get_child_from_string(f"{ns}:Gewicht")
        for e in eingaben or [input("Sollgewicht in g: ")]:
            await setzen(soll, e)
        await setzen(gewicht, "1,0")   # nur lesbar


asyncio.run(main(sys.argv[1:]))
