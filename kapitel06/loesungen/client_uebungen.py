"""Kapitel 6, Übungen 1 bis 4."""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from asyncua import Client, ua  # noqa: E402
from asyncua.common.methods import call_method_with_variants  # noqa: E402

from client import NS_URI, URL, aufruf_mit_details, versuch  # noqa: E402

TEXTE = {
    "BadOutOfRange": "Wert außerhalb des zulässigen Bereichs",
    "BadTypeMismatch": "falscher Datentyp",
    "BadInvalidArgument": "ungültiger Wert",
}


def klartext(ergebnis, eingaenge):
    """Übung 4: aus (Status, [Status je Argument]) und InputArguments eine Meldung bauen."""
    status, je_argument = ergebnis
    if status == "Good":
        return "Auftrag angenommen"
    zeilen = [f"{a.Name}: {TEXTE.get(s, s)}" for a, s in zip(eingaenge, je_argument) if s != "Good"]
    return "; ".join(zeilen) or f"Aufruf abgelehnt ({status})"


def args(soll, anzahl):
    return [ua.Variant(soll, ua.VariantType.Double), ua.Variant(anzahl, ua.VariantType.Int32)]


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")
        m = {n: (await station.get_child_from_string(f"{ns}:{n}")) for n in
             ("Starten", "Stoppen", "AuftragLaden", "ZaehlerZuruecksetzen")}
        laden = m["AuftragLaden"].nodeid

        await versuch("Starten", station.call_method(m["Starten"].nodeid))
        await asyncio.sleep(1.1)
        await versuch("AuftragLaden(330, 100) während Lauf", call_method_with_variants(station, laden, args(330.0, 100)))
        await versuch("Stoppen", station.call_method(m["Stoppen"].nodeid))
        await versuch("AuftragLaden(330, 100) im Stillstand", call_method_with_variants(station, laden, args(330.0, 100)))
        await versuch("ZaehlerZuruecksetzen", station.call_method(m["ZaehlerZuruecksetzen"].nodeid))
        await versuch("ZaehlerZuruecksetzen (nochmal)", station.call_method(m["ZaehlerZuruecksetzen"].nodeid))

        drei = args(330.0, 100) + [ua.Variant(1, ua.VariantType.Int32)]
        await versuch("AuftragLaden mit drei Argumenten", call_method_with_variants(station, laden, drei))

        eingaenge = await (await m["AuftragLaden"].get_child_from_string("0:InputArguments")).read_value()
        for a in (args(5000.0, 100), args(5000.0, 0), args(330.0, 10)):
            erg = await aufruf_mit_details(client, station, laden, a)
            print(f"Meldung für ({a[0].Value}, {a[1].Value}):", klartext(erg, eingaenge))
        falsch = [ua.Variant("330", ua.VariantType.String), ua.Variant(100, ua.VariantType.Int32)]
        print("Meldung für ('330', 100):", klartext(await aufruf_mit_details(client, station, laden, falsch), eingaenge))


asyncio.run(main())
