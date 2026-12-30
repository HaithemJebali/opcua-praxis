"""Kapitel 13, Übung 3: mitschnitt.py mit zusätzlich Aes256_Sha256_RsaPss.

Leitet localhost:4841 an localhost:4840 weiter, liest einmal die Charge
ohne und einmal mit Verschlüsselung und sucht den Klartext in den Bytes.
Der Server muss mit --offen laufen.
"""
import asyncio
from pathlib import Path

from asyncua import Client, ua
from asyncua.crypto.security_policies import SecurityPolicyAes256Sha256RsaPss, SecurityPolicyBasic256Sha256

HIER = Path(__file__).parent.parent
GEHEIM = b"C-4711-GEHEIM"
mitgeschnitten = bytearray()


async def weiter(r, w):
    try:
        while data := await r.read(65536):
            mitgeschnitten.extend(data)
            w.write(data)
            await w.drain()
    except ConnectionError:
        pass
    finally:
        w.close()


async def verbindung(cr, cw):
    sr, sw = await asyncio.open_connection("127.0.0.1", 4840)
    await asyncio.gather(weiter(cr, sw), weiter(sr, cw))


async def lesen(client):
    async with client:
        charge = await client.nodes.objects.get_child_from_string("2:Abfuellstation/2:Charge")
        return await charge.read_value()


async def main():
    proxy = await asyncio.start_server(verbindung, "127.0.0.1", 4841)
    url = "opc.tcp://localhost:4841/abfuellstation/"

    mitgeschnitten.clear()
    wert = await lesen(Client(url))
    print(f"Ohne Sicherheit: gelesen {wert}, {len(mitgeschnitten)} Bytes, Klartext gefunden: {GEHEIM in mitgeschnitten}")

    mitgeschnitten.clear()
    client = Client(url)
    client.application_uri = "urn:beispiel:leitstand"
    await client.set_security(SecurityPolicyBasic256Sha256, certificate=str(HIER / "pki" / "leitstand.der"),
                              private_key=str(HIER / "pki" / "leitstand.pem"),
                              mode=ua.MessageSecurityMode.SignAndEncrypt)
    wert = await lesen(client)
    print(f"SignAndEncrypt: gelesen {wert}, {len(mitgeschnitten)} Bytes, Klartext gefunden: {GEHEIM in mitgeschnitten}")

    mitgeschnitten.clear()
    client = Client(url)
    client.application_uri = "urn:beispiel:leitstand"
    await client.set_security(SecurityPolicyBasic256Sha256, certificate=str(HIER / "pki" / "leitstand.der"),
                              private_key=str(HIER / "pki" / "leitstand.pem"),
                              mode=ua.MessageSecurityMode.Sign)
    wert = await lesen(client)
    print(f"Sign: gelesen {wert}, {len(mitgeschnitten)} Bytes, Klartext gefunden: {GEHEIM in mitgeschnitten}")

    mitgeschnitten.clear()
    client = Client(url)
    client.application_uri = "urn:beispiel:leitstand"
    await client.set_security(SecurityPolicyAes256Sha256RsaPss, certificate=str(HIER / "pki" / "leitstand.der"),
                              private_key=str(HIER / "pki" / "leitstand.pem"),
                              mode=ua.MessageSecurityMode.SignAndEncrypt)
    wert = await lesen(client)
    print(f"Aes256 SignAndEncrypt: gelesen {wert}, {len(mitgeschnitten)} Bytes, "
          f"Klartext gefunden: {GEHEIM in mitgeschnitten}")
    proxy.close()


if __name__ == "__main__":
    asyncio.run(main())
