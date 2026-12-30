"""Kapitel 16, Übungen 1, 2 und 4 aus asyncua.

python3 client_python_uebungen.py            Stoppen aufrufen, write_value mit Zeitstempel versuchen
python3 client_python_uebungen.py --sicher   mit Leitstand-Zertifikat aus Kapitel 13 verbinden
"""
import asyncio
import sys
from pathlib import Path

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyBasic256Sha256

URL = "opc.tcp://localhost:4840"
NS_URI = "urn:beispiel:abfuellstation"
PKI = Path(__file__).parent.parent.parent / "kapitel13" / "pki"


async def main():
    client = Client(URL)
    if "--sicher" in sys.argv:
        client.application_uri = "urn:beispiel:leitstand"
        await client.set_security(SecurityPolicyBasic256Sha256, certificate=str(PKI / "leitstand.der"),
                                  private_key=str(PKI / "leitstand.pem"),
                                  server_certificate=str(PKI / "server.der"),
                                  mode=ua.MessageSecurityMode.SignAndEncrypt)
    async with client:
        ns = await client.get_namespace_index(NS_URI)
        station = client.get_node(ua.NodeId("Abfuellstation", ns))
        soll = client.get_node(ua.NodeId("Abfuellstation.Sollgewicht", ns))
        stueck = client.get_node(ua.NodeId("Abfuellstation.Stueck", ns))
        if "--sicher" in sys.argv:
            print("verbunden mit", client.security_policy.URI.rsplit("#", 1)[-1], ", Stueck =", await stueck.read_value())
            return
        for name in ("Starten", "Stoppen"):
            await station.call_method(ua.NodeId(f"Abfuellstation.{name}", ns))
            await asyncio.sleep(0.5)
            print(f"nach {name}: Stueck = {await stueck.read_value()}")
        await asyncio.sleep(0.5)
        print("eine halbe Sekunde später: Stueck =", await stueck.read_value())
        try:
            await soll.write_value(250.0, ua.VariantType.Double)
            print("write_value(250.0): Good, Sollgewicht jetzt", await soll.read_value())
        except ua.UaStatusCodeError as e:
            print("write_value(250.0):", ua.StatusCode(e.code).name)


asyncio.run(main())
