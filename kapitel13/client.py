"""Kapitel 13: Endpunkte erkunden und sicher verbinden.

python3 client.py [leitstand|fremd]
"""
import asyncio
import sys
from pathlib import Path

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyBasic256Sha256
from asyncua.crypto.truststore import TrustStore
from asyncua.crypto.validator import CertificateValidator, CertificateValidatorOptions

URL = "opc.tcp://localhost:4840/abfuellstation/"
HIER = Path(__file__).parent
WER = sys.argv[1] if len(sys.argv) > 1 else "leitstand"
URI = {"leitstand": "urn:beispiel:leitstand", "fremd": "urn:beispiel:fremder-client"}[WER]


async def endpunkte():
    for ep in await Client(URL).connect_and_get_server_endpoints():
        politik = ep.SecurityPolicyUri.rsplit("#", 1)[-1]
        tokens = [t.TokenType.name for t in ep.UserIdentityTokens]
        print(f"  {politik:22} {ep.SecurityMode.name:15} Stufe {ep.SecurityLevel:3} {tokens}")


async def sicherer_client():
    client = Client(URL)
    client.application_uri = URI                       # muss zum Zertifikat passen
    await client.set_security(SecurityPolicyBasic256Sha256,
                              certificate=str(HIER / "pki" / f"{WER}.der"),
                              private_key=str(HIER / "pki" / f"{WER}.pem"),
                              mode=ua.MessageSecurityMode.SignAndEncrypt)
    return client


async def versuch(text, client):
    try:
        async with client:
            charge = await client.nodes.objects.get_child_from_string("2:Abfuellstation/2:Charge")
            print(f"{text}: verbunden, Charge = {await charge.read_value()}")
    except ua.UaStatusCodeError as e:
        print(f"{text}: {ua.StatusCode(e.code).name}")
    except Exception as e:
        print(f"{text}: {type(e).__name__}: {e}")


async def main():
    print("Endpunkte des Servers:")
    await endpunkte()

    await versuch("Ohne Sicherheit", Client(URL))

    client = await sicherer_client()
    await versuch(f"Basic256Sha256 als {WER}", client)

    # Auch der Client prüft den Server: nur Zertifikate aus dem Ordner zählen
    for ordner in ("server_vertraut", "anderer_server"):
        client = await sicherer_client()
        speicher = TrustStore([HIER / ordner], [])
        await speicher.load()
        client.certificate_validator = CertificateValidator(
            CertificateValidatorOptions.TRUSTED_VALIDATION | CertificateValidatorOptions.PEER_SERVER, speicher)
        await versuch(f"Mit Serverprüfung ({ordner}/)", client)


if __name__ == "__main__":
    asyncio.run(main())
