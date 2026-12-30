"""Kapitel 14: Benutzer und Rollen der Abfüllstation."""
import hashlib
import hmac
import os

from asyncua import ua
from asyncua.common.utils import Buffer
from asyncua.crypto.permission_rules import User, UserRole
from asyncua.ua.ua_binary import struct_from_binary

READ = ua.NodeId(ua.ObjectIds.ReadRequest_Encoding_DefaultBinary)
WRITE = ua.NodeId(ua.ObjectIds.WriteRequest_Encoding_DefaultBinary)
CALL = ua.NodeId(ua.ObjectIds.CallRequest_Encoding_DefaultBinary)
ADD_NODES = ua.NodeId(ua.ObjectIds.AddNodesRequest_Encoding_DefaultBinary)


def passwort_hash(passwort, salz):
    return hashlib.scrypt(passwort.encode(), salt=salz, n=2**14, r=8, p=1)


class Benutzerverwaltung:
    """Prüft Benutzername und Passwort; speichert nur Salz und Hash."""

    def __init__(self):
        self._konten = {}                      # name -> (salz, hash, rolle)

    def anlegen(self, name, passwort, rolle):
        salz = os.urandom(16)
        self._konten[name] = (salz, passwort_hash(passwort, salz), rolle)

    def get_user(self, iserver, username=None, password=None, certificate=None):
        if username not in self._konten or password is None:
            return None                        # None lehnt die Anmeldung ab
        salz, gespeichert, rolle = self._konten[username]
        if not hmac.compare_digest(gespeichert, passwort_hash(password, salz)):
            return None
        stufe = UserRole.Admin if rolle == "admin" else UserRole.User
        return User(role=stufe, name=username)


class Rechte:
    """Entscheidet je Anfrage: wer darf was – und bei Write auch: welchen Knoten."""

    def __init__(self, rollen, schreibbar_fuer_bediener):
        self._rollen = rollen                  # name -> "beobachter" | "bediener" | "admin"
        self._schreibbar = set(schreibbar_fuer_bediener)

    def check_validity(self, user, action_type_id, body):
        rolle = self._rollen.get(user.name) if user else None
        if rolle == "admin":
            return True
        if rolle is None:
            return False
        if action_type_id == ADD_NODES:
            return False
        if action_type_id == WRITE:
            if rolle != "bediener":
                return False
            # body ist die noch kodierte Anfrage: eine Kopie dekodieren, das Original bleibt unberührt
            parameter = struct_from_binary(ua.WriteParameters, Buffer(bytes(body)))
            return all(n.NodeId in self._schreibbar for n in parameter.NodesToWrite)
        if action_type_id == CALL:
            return rolle == "bediener"
        return True                            # Lesen, Browsen, Abonnieren
