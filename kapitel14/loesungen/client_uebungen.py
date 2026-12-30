"""Kapitel 14, Übungen 1, 3 und 4: ausprobieren, was qualitaet und bediener dürfen."""
import asyncio
from datetime import UTC, datetime, timedelta
from pathlib import Path

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyBasic256Sha256

URL = "opc.tcp://localhost:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
PKI = Path(__file__).parent.parent / "pki"


async def ergebnis(coro):
    try:
        r = await coro
        if isinstance(r, list) and r and isinstance(r[0], ua.StatusCode):
            return [s.name for s in r]
        return "ok"
    except ua.UaStatusCodeError as e:
        return ua.StatusCode(e.code).name


async def verbinden(benutzer, passwort):
    client = Client(URL)
    client.application_uri = "urn:beispiel:leitstand"
    await client.set_security(SecurityPolicyBasic256Sha256, certificate=str(PKI / "leitstand.der"),
                              private_key=str(PKI / "leitstand.pem"))
    client.set_user(benutzer)
    client.set_password(passwort)
    await client.connect()
    return client


async def main():
    jetzt = datetime.now(UTC)
    client = await verbinden("pruefer", "qs-2026")
    try:
        ns = await client.get_namespace_index(NS_URI)
        soll = client.get_node(ua.NodeId("Abfuellstation.Sollgewicht", ns))
        station = client.get_node(ua.NodeId("Abfuellstation", ns))
        print("qualitaet: lesen", await ergebnis(soll.read_value()),
              "| Historie", await ergebnis(soll.read_raw_history(jetzt - timedelta(minutes=5), jetzt)),
              "| schreiben", await ergebnis(soll.write_value(330.0, ua.VariantType.Double)),
              "| Starten", await ergebnis(station.call_method(ua.NodeId("Abfuellstation.Starten", ns))),
              "| Subscription", await ergebnis(client.create_subscription(500, None)))
    finally:
        await client.disconnect()

    client = await verbinden("bediener", "abfuellen-2026")
    try:
        ns = await client.get_namespace_index(NS_URI)
        station = client.get_node(ua.NodeId("Abfuellstation", ns))
        soll = client.get_node(ua.NodeId("Abfuellstation.Sollgewicht", ns))
        stueck = client.get_node(ua.NodeId("Abfuellstation.Stueck", ns))
        print("bediener: Starten", await ergebnis(station.call_method(ua.NodeId("Abfuellstation.Starten", ns))),
              "| Stoppen", await ergebnis(station.call_method(ua.NodeId("Abfuellstation.Stoppen", ns))))
        print("bediener: nur Sollgewicht", await ergebnis(client.write_values(
            [soll], [480.0])))
        print("bediener: Sollgewicht und Stueck in einer Anfrage", await ergebnis(client.write_values(
            [soll, stueck], [470.0, 0])))
        print("bediener: Sollgewicht danach", await soll.read_value())
    finally:
        await client.disconnect()


asyncio.run(main())
