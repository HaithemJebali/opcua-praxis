"""Kapitel 13: selbstsignierte Zertifikate für Server und Clients erzeugen."""
import asyncio
import socket
from pathlib import Path

from asyncua.crypto.cert_gen import setup_self_signed_certificate
from cryptography.x509.oid import ExtendedKeyUsageOID

ORDNER = Path(__file__).parent / "pki"
HOST = socket.gethostname()

ANWENDUNGEN = {
    "server": ("urn:beispiel:abfuellstation:server", ExtendedKeyUsageOID.SERVER_AUTH),
    "leitstand": ("urn:beispiel:leitstand", ExtendedKeyUsageOID.CLIENT_AUTH),
    "fremd": ("urn:beispiel:fremder-client", ExtendedKeyUsageOID.CLIENT_AUTH),
}


async def main():
    ORDNER.mkdir(exist_ok=True)
    for name, (uri, verwendung) in ANWENDUNGEN.items():
        await setup_self_signed_certificate(
            ORDNER / f"{name}.pem", ORDNER / f"{name}.der", uri, HOST, [verwendung],
            {"commonName": name, "organizationName": "Beispiel Abfülltechnik", "countryName": "DE"})
        print(f"{name}: {uri}")


if __name__ == "__main__":
    asyncio.run(main())
