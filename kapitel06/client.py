"""Kapitel 6: Methoden aufrufen."""
import asyncio

from asyncua import Client, ua
from asyncua.common.methods import call_method_with_variants

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"


async def versuch(text, coro):
    try:
        ergebnis = await coro
        print(f"{text}: ok, Ergebnis {ergebnis!r}")
    except ua.UaStatusCodeError as e:
        print(f"{text}: {ua.StatusCode(e.code).name}")


async def aufruf_mit_details(client, objekt, methode, argumente):
    """Call-Dienst direkt: liefert auch die Ergebnisse je Argument."""
    anfrage = ua.CallMethodRequest(ObjectId=objekt.nodeid, MethodId=methode, InputArguments=argumente)
    ergebnis = (await client.uaclient.call([anfrage]))[0]
    return ergebnis.StatusCode.name, [s.name for s in ergebnis.InputArgumentResults]


async def main():
    async with Client(URL) as client:
        ns = await client.get_namespace_index(NS_URI)
        station = await client.nodes.objects.get_child_from_string(f"{ns}:Abfuellstation")

        starten = (await station.get_child_from_string(f"{ns}:Starten")).nodeid
        stoppen = (await station.get_child_from_string(f"{ns}:Stoppen")).nodeid
        methode = await station.get_child_from_string(f"{ns}:AuftragLaden")
        laden = methode.nodeid
        eingaenge = await (await methode.get_child_from_string("0:InputArguments")).read_value()
        ausgaenge = await (await methode.get_child_from_string("0:OutputArguments")).read_value()
        for a in eingaenge:
            print(f"Eingang {a.Name}: {ua.VariantType(a.DataType.Identifier).name} – {a.Description.Text}")
        for a in ausgaenge:
            print(f"Ausgang {a.Name}: {ua.VariantType(a.DataType.Identifier).name} – {a.Description.Text}")

        await versuch("Starten", station.call_method(starten))
        await versuch("Starten (zweites Mal)", station.call_method(starten))
        await versuch("AuftragLaden(330, 100)", call_method_with_variants(
            station, laden, [ua.Variant(330.0, ua.VariantType.Double), ua.Variant(100, ua.VariantType.Int32)]))
        await versuch("AuftragLaden(5000, 100)", call_method_with_variants(
            station, laden, [ua.Variant(5000.0, ua.VariantType.Double), ua.Variant(100, ua.VariantType.Int32)]))
        print("  Details:", await aufruf_mit_details(
            client, station, laden, [ua.Variant(5000.0, ua.VariantType.Double), ua.Variant(100, ua.VariantType.Int32)]))
        await versuch("AuftragLaden(330)", call_method_with_variants(
            station, laden, [ua.Variant(330.0, ua.VariantType.Double)]))
        await versuch("AuftragLaden('330', 100)", call_method_with_variants(
            station, laden, [ua.Variant("330", ua.VariantType.String), ua.Variant(100, ua.VariantType.Int32)]))
        print("  Details:", await aufruf_mit_details(
            client, station, laden, [ua.Variant("330", ua.VariantType.String), ua.Variant(100, ua.VariantType.Int32)]))
        await versuch("AuftragLaden(330, 100) mit Python-Zahlen", station.call_method(laden, 330.0, 100))
        await asyncio.sleep(0.5)
        for name in ("Laeuft", "Sollgewicht", "Auftrag"):
            v = await (await station.get_child_from_string(f"{ns}:{name}")).read_value()
            print(f"{name} = {v}")
        await versuch("Stoppen", station.call_method(stoppen))


if __name__ == "__main__":
    asyncio.run(main())
