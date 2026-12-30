"""Kapitel 14, Übungen 1 bis 3: Rolle qualitaet, Konten aus JSON, Methoden einzeln erlauben."""
import hashlib
import hmac
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from asyncua import ua  # noqa: E402
from asyncua.common.utils import Buffer  # noqa: E402
from asyncua.crypto.permission_rules import User, UserRole  # noqa: E402
from asyncua.ua.ua_binary import struct_from_binary  # noqa: E402

from benutzer import ADD_NODES, CALL, WRITE, passwort_hash  # noqa: E402

HISTORY_READ = ua.NodeId(ua.ObjectIds.HistoryReadRequest_Encoding_DefaultBinary)
CREATE_SUBSCRIPTION = ua.NodeId(ua.ObjectIds.CreateSubscriptionRequest_Encoding_DefaultBinary)
CREATE_MONITORED_ITEMS = ua.NodeId(ua.ObjectIds.CreateMonitoredItemsRequest_Encoding_DefaultBinary)


def konto(name, passwort, rolle):
    """Übung 2: ein Eintrag für die Kontendatei (Salz und Hash hexadezimal)."""
    salz = os.urandom(16)
    return {"name": name, "salz": salz.hex(), "hash": passwort_hash(passwort, salz).hex(), "rolle": rolle}


class Kontendatei:
    """Übung 2: Benutzerverwaltung, die ihre Konten aus einer JSON-Datei liest."""

    def __init__(self, pfad):
        with open(pfad, encoding="utf-8") as f:
            self._konten = {k["name"]: (bytes.fromhex(k["salz"]), bytes.fromhex(k["hash"]), k["rolle"])
                            for k in json.load(f)}

    def rollen(self):
        return {name: rolle for name, (_, _, rolle) in self._konten.items()}

    def get_user(self, iserver, username=None, password=None, certificate=None):
        if username not in self._konten or password is None:
            return None
        salz, gespeichert, rolle = self._konten[username]
        if not hmac.compare_digest(gespeichert, passwort_hash(password, salz)):
            return None
        return User(role=UserRole.Admin if rolle == "admin" else UserRole.User, name=username)


class RechteErweitert:
    """Regelwerk aus Kapitel 14 mit Rolle qualitaet (Übung 1) und Methodenliste (Übung 3)."""

    def __init__(self, rollen, schreibbar_fuer_bediener, methoden_fuer_bediener):
        self._rollen = rollen
        self._schreibbar = set(schreibbar_fuer_bediener)
        self._methoden = set(methoden_fuer_bediener)

    def check_validity(self, user, action_type_id, body):
        rolle = self._rollen.get(user.name) if user else None
        if rolle == "admin":
            return True
        if rolle is None or action_type_id == ADD_NODES:
            return False
        if rolle == "qualitaet":
            # lesen, browsen und Historie lesen ja – schreiben, aufrufen und abonnieren nein
            return action_type_id not in (WRITE, CALL, CREATE_SUBSCRIPTION, CREATE_MONITORED_ITEMS)
        if action_type_id == WRITE:
            if rolle != "bediener":
                return False
            parameter = struct_from_binary(ua.WriteParameters, Buffer(bytes(body)))
            return all(n.NodeId in self._schreibbar for n in parameter.NodesToWrite)
        if action_type_id == CALL:
            if rolle != "bediener":
                return False
            parameter = struct_from_binary(ua.CallParameters, Buffer(bytes(body)))
            return all(m.MethodId in self._methoden for m in parameter.MethodsToCall)
        return True
