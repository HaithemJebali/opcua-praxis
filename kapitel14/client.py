"""Kapitel 14: anmelden und ausprobieren, was jede Rolle darf."""
import asyncio
from pathlib import Path

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyBasic256Sha256

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
HIER = Path(__file__).parent


async def ergebnis(coro):
    try:
        await coro
        return "ok"
    except ua.UaStatusCodeError as e:
        return ua.StatusCode(e.code).name


async def als(benutzer, passwort):
    client = Client(URL)
    client.application_uri = "urn:beispiel:leitstand"
    await client.set_security(SecurityPolicyBasic256Sha256, certificate=str(HIER / "pki" / "leitstand.der"),
                              private_key=str(HIER / "pki" / "leitstand.pem"))
    if benutzer:
        client.set_user(benutzer)
        client.set_password(passwort)
    try:
        await client.connect()
    except ua.UaStatusCodeError as e:
        print(f"{benutzer or 'anonym':11} Anmeldung: {ua.StatusCode(e.code).name}")
        return
    try:
        ns = await client.get_namespace_index(NS_URI)
        station = client.get_node(ua.NodeId("Abfuellstation", ns))
        soll = client.get_node(ua.NodeId("Abfuellstation.Sollgewicht", ns))
        stueck = client.get_node(ua.NodeId("Abfuellstation.Stueck", ns))
        starten = ua.NodeId("Abfuellstation.Starten", ns)
        lesen = await ergebnis(soll.read_value())
        soll_schreiben = await ergebnis(soll.write_value(330.0, ua.VariantType.Double))
        stueck_schreiben = await ergebnis(stueck.write_value(0, ua.VariantType.Int32))
        aufrufen = await ergebnis(station.call_method(starten))
        anlegen = await ergebnis(station.add_variable(ns, "Neu", 1.0))
        print(f"{benutzer:11} lesen {lesen} | Sollgewicht {soll_schreiben} | Stueck {stueck_schreiben}"
              f" | Starten {aufrufen} | Knoten anlegen {anlegen}")
    finally:
        await client.disconnect()


async def main():
    await als(None, None)
    await als("bediener", "falsch")
    await als("beobachter", "nur-schauen")
    await als("bediener", "abfuellen-2026")
    await als("admin", "sehr-geheim-2026")


if __name__ == "__main__":
    asyncio.run(main())
