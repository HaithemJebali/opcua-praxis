"""Kapitel 14: Anmeldung mit Benutzername und Passwort, Rechte je Rolle."""
import asyncio
import logging
from pathlib import Path

from asyncua import Server, ua, uamethod

from benutzer import Benutzerverwaltung, Rechte

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
HIER = Path(__file__).parent

ROLLEN = {"beobachter": "beobachter", "bediener": "bediener", "admin": "admin"}


@uamethod
def starten(parent):
    return None


async def main():
    logging.basicConfig(level=logging.WARNING)
    verwaltung = Benutzerverwaltung()
    verwaltung.anlegen("beobachter", "nur-schauen", "beobachter")
    verwaltung.anlegen("bediener", "abfuellen-2026", "bediener")
    verwaltung.anlegen("admin", "sehr-geheim-2026", "admin")

    server = Server(user_manager=verwaltung)
    await server.init()
    server.set_endpoint(URL)
    await server.set_application_uri("urn:beispiel:abfuellstation:server")
    await server.load_certificate(HIER / "pki" / "server.der")
    await server.load_private_key(HIER / "pki" / "server.pem")
    server.set_identity_tokens([ua.UserNameIdentityToken])          # keine anonymen Clients

    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object_with_id(
        ua.NodeId("Abfuellstation", ns), ua.QualifiedName("Abfuellstation", ns))
    soll = await station.add_variable_with_id(
        ua.NodeId("Abfuellstation.Sollgewicht", ns), ua.QualifiedName("Sollgewicht", ns),
        ua.Variant(500.0, ua.VariantType.Double))
    zaehler = await station.add_variable_with_id(
        ua.NodeId("Abfuellstation.Stueck", ns), ua.QualifiedName("Stueck", ns), ua.Variant(0, ua.VariantType.Int32))
    await soll.set_writable()
    await zaehler.set_writable()
    await station.add_method_with_id(ua.NodeId("Abfuellstation.Starten", ns), ua.QualifiedName("Starten", ns),
                                     starten, [], [])

    server.set_security_policy([ua.SecurityPolicyType.Basic256Sha256_SignAndEncrypt],
                               permission_ruleset=Rechte(ROLLEN, [soll.nodeid]))
    async with server:
        while True:
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
