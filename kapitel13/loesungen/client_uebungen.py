"""Kapitel 13, Übungen 1, 2 und 4.

python3 client_uebungen.py aes128          mit Aes128_Sha256_RsaOaep verbinden
python3 client_uebungen.py falscher-uri    ApplicationUri passt nicht zum Zertifikat
python3 client_uebungen.py ca              mit dem Zertifikat der eigenen Zertifizierungsstelle
"""
import asyncio
import sys
from pathlib import Path

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyAes128Sha256RsaOaep, SecurityPolicyBasic256Sha256

URL = "opc.tcp://localhost:4840/abfuellstation/"
PKI = Path(__file__).parent.parent / "pki"
CA = Path(__file__).parent / "ca"
FALL = sys.argv[1]


async def main():
    if FALL == "aes128":
        for ep in await Client(URL).connect_and_get_server_endpoints():
            print(f"  {ep.SecurityPolicyUri.rsplit('#', 1)[-1]:22} {ep.SecurityMode.name:15} Stufe {ep.SecurityLevel}")
    politik = SecurityPolicyAes128Sha256RsaOaep if FALL == "aes128" else SecurityPolicyBasic256Sha256
    zert, schluessel, uri = PKI / "leitstand.der", PKI / "leitstand.pem", "urn:beispiel:leitstand"
    if FALL == "falscher-uri":
        uri = "urn:beispiel:jemand-anders"
    if FALL == "ca":
        zert, schluessel, uri = CA / "client.der", CA / "client.pem", "urn:beispiel:ca-client"
    client = Client(URL)
    client.application_uri = uri
    await client.set_security(politik, certificate=str(zert), private_key=str(schluessel),
                              mode=ua.MessageSecurityMode.SignAndEncrypt)
    try:
        async with client:
            charge = await client.nodes.objects.get_child_from_string("2:Abfuellstation/2:Charge")
            print(f"{FALL}: verbunden, Charge = {await charge.read_value()}")
    except ua.UaStatusCodeError as e:
        print(f"{FALL}: {ua.StatusCode(e.code).name}")
    except Exception as e:                                    # noqa: BLE001
        print(f"{FALL}: {type(e).__name__}: {e}")


asyncio.run(main())
