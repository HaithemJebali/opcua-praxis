"""Kapitel 9, Übungen 1 bis 4: Typenschilder ausgeben, Pflichtangaben prüfen, Stueck lesen."""
import asyncio

from asyncua import Client, ua

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
DI_URI = "http://opcfoundation.org/UA/DI/"
MACHINERY_URI = "http://opcfoundation.org/UA/Machinery/"
PFLICHT = ("Manufacturer", "SerialNumber", "ProductInstanceUri")


async def identifikation(maschine, di):
    for a in await maschine.get_referenced_nodes(refs=ua.NodeIds.HasAddIn):
        if await a.read_browse_name() == ua.QualifiedName("Identification", di):
            return a
    return None


async def pruefen(client, maschine, di):
    """Übung 3: fehlende oder leere Pflicht-Properties als Liste."""
    ident = await identifikation(maschine, di)
    if ident is None:
        return ["Identification fehlt"]
    vorhanden = {}
    for k in await ident.get_children(refs=ua.NodeIds.HasProperty):
        wert = await k.read_value()
        vorhanden[(await k.read_browse_name()).Name] = wert.Text if isinstance(wert, ua.LocalizedText) else wert
    return [f"{p} fehlt" if p not in vorhanden else f"{p} leer" for p in PFLICHT if not vorhanden.get(p)]


async def main():
    async with Client(URL) as client:
        uris = await client.get_namespace_array()
        di, mns = uris.index(DI_URI), uris.index(MACHINERY_URI)
        ns = await client.get_namespace_index(NS_URI)                          # Übung 4
        machines = client.get_node(ua.NodeId(1001, mns))
        for maschine in await machines.get_children(refs=ua.NodeIds.Organizes):
            print("Maschine:", (await maschine.read_display_name()).Text)
            ident = await identifikation(maschine, di)
            for k in await ident.get_children(refs=ua.NodeIds.HasProperty):
                name = (await k.read_browse_name()).Name
                if name in ("Model", "YearOfConstruction", "SerialNumber"):
                    dt = await client.get_node(await k.read_data_type()).read_browse_name()
                    wert = await k.read_value()
                    print(f"  {name}: {wert.Text if isinstance(wert, ua.LocalizedText) else wert} ({dt.Name})")
            print("  Prüfung:", await pruefen(client, maschine, di) or "vollständig")
            stueck = await maschine.get_child_from_string(f"{ns}:Stueck")
            print(f"  Stueck (Namensraum {ns}):", await stueck.read_value())


asyncio.run(main())
