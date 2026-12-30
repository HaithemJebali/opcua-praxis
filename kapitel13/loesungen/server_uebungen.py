"""Kapitel 13, Übungen: der Server aus dem Kapitel, mit --aes128 zusätzlich Aes128_Sha256_RsaOaep.

python3 server.py            nimmt jedes Client-Zertifikat an (Voreinstellung von asyncua)
python3 server.py --pruefen  nimmt nur Clients an, deren Zertifikat in vertraut/ liegt
                             (anderer Ordner: --vertraut=PFAD)
python3 server.py --offen    bietet zusätzlich Endpunkte ohne Sicherheit und nur mit Signatur an (zum Vergleich)
"""
import asyncio
import logging
import sys
from pathlib import Path

from asyncua import Server, ua
from asyncua.crypto.truststore import TrustStore
from asyncua.crypto.validator import CertificateValidator, CertificateValidatorOptions

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
HIER = Path(__file__).parent.parent


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    await server.set_application_uri("urn:beispiel:abfuellstation:server")   # wie im Zertifikat
    await server.load_certificate(HIER / "pki" / "server.der")
    await server.load_private_key(HIER / "pki" / "server.pem")
    politiken = [
        ua.SecurityPolicyType.Basic256Sha256_SignAndEncrypt,
        ua.SecurityPolicyType.Aes256Sha256RsaPss_SignAndEncrypt,
    ]
    if "--aes128" in sys.argv:                                   # Übung 1
        politiken.append(ua.SecurityPolicyType.Aes128Sha256RsaOaep_SignAndEncrypt)
    if "--offen" in sys.argv:
        politiken += [ua.SecurityPolicyType.Basic256Sha256_Sign, ua.SecurityPolicyType.NoSecurity]
    server.set_security_policy(politiken)

    if "--pruefen" in sys.argv:
        ordner = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--vertraut=")), HIER / "vertraut")
        speicher = TrustStore([Path(ordner)], [])
        await speicher.load()
        pruefer = CertificateValidator(
            CertificateValidatorOptions.TRUSTED_VALIDATION | CertificateValidatorOptions.PEER_CLIENT, speicher)
        server.set_certificate_validator(pruefer)

    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    await station.add_variable(ns, "Charge", "C-4711-GEHEIM", varianttype=ua.VariantType.String)
    async with server:
        while True:
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
