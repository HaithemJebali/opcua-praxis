"""Kapitel 14, Übungen: Server mit Konten aus konten.json und erweitertem Regelwerk."""
import asyncio
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from asyncua import Server, ua, uamethod  # noqa: E402

from benutzer_uebungen import Kontendatei, RechteErweitert  # noqa: E402

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
HIER = Path(__file__).parent


@uamethod
def nichts(parent):
    return None


async def main():
    verwaltung = Kontendatei(HIER / "konten.json")
    server = Server(user_manager=verwaltung)
    await server.init()
    server.set_endpoint(URL)
    await server.set_application_uri("urn:beispiel:abfuellstation:server")
    await server.load_certificate(HIER.parent / "pki" / "server.der")
    await server.load_private_key(HIER.parent / "pki" / "server.pem")
    server.set_identity_tokens([ua.UserNameIdentityToken])
    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object_with_id(ua.NodeId("Abfuellstation", ns),
                                                            ua.QualifiedName("Abfuellstation", ns))
    soll = await station.add_variable_with_id(ua.NodeId("Abfuellstation.Sollgewicht", ns),
                                              ua.QualifiedName("Sollgewicht", ns), ua.Variant(500.0, ua.VariantType.Double))
    zaehler = await station.add_variable_with_id(ua.NodeId("Abfuellstation.Stueck", ns), ua.QualifiedName("Stueck", ns),
                                                 ua.Variant(0, ua.VariantType.Int32))
    await soll.set_writable()
    await zaehler.set_writable()
    methoden = {}
    for name in ("Starten", "Stoppen"):
        m = await station.add_method_with_id(ua.NodeId(f"Abfuellstation.{name}", ns), ua.QualifiedName(name, ns),
                                             nichts, [], [])
        methoden[name] = m.nodeid
    server.set_security_policy([ua.SecurityPolicyType.Basic256Sha256_SignAndEncrypt],
                               permission_ruleset=RechteErweitert(verwaltung.rollen(), [soll.nodeid],
                                                                  [methoden["Starten"]]))
    async with server:
        await server.historize_node_data_change(soll, period=timedelta(hours=1))
        print("Server läuft.", flush=True)
        while True:
            await asyncio.sleep(1)


asyncio.run(main())
