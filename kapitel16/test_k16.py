import os
import socket
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from laborhilfe import node_opcua_lesen, python_ausgabe  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "opc.tcp://localhost:4840"


class CServer:
    def __enter__(self):
        subprocess.run(["make", "-s"], cwd=HIER, check=True)
        self.p = subprocess.Popen([os.path.join(HIER, "server")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", 4840), timeout=0.2).close()
                return self
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("Server startet nicht")

    def __exit__(self, *a):
        self.p.terminate()
        self.p.wait()


def test_c_client():
    with CServer():
        out = subprocess.run([os.path.join(HIER, "client"), URL], capture_output=True, text=True, timeout=30).stdout
    for zeile in ["Namensraum: 2 (Good)", "Starten: Good", "Starten: BadInvalidState",
                  "Sollgewicht 330 schreiben: Good", "Sollgewicht 5000 schreiben: BadOutOfRange",
                  "Sollgewicht jetzt: 330.0"]:
        assert zeile in out, zeile
    teile = out.split("Stueck in 1 s: ")[1].split()
    a, b = teile[0], teile[2]
    assert 8 <= int(b) - int(a) <= 12


def test_python_client_und_node_opcua():
    with CServer():
        rc, out, err = python_ausgabe("client_python.py", cwd=HIER)
        n = node_opcua_lesen(URL, "/2:Abfuellstation/2:Sollgewicht")
    assert rc == 0, err
    for zeile in ["Server: open62541 OPC UA Server", "NodeId Sollgewicht: ns=2;s=Abfuellstation.Sollgewicht",
                  "write_value(250.0): BadWriteNotSupported", "Sollgewicht 250.0 als Double: Good",
                  "Sollgewicht 2.0 als Double: BadOutOfRange", "Sollgewicht 250.0 als Float: BadTypeMismatch",
                  "Sollgewicht jetzt: 250.0", "Stueck schreiben: BadNotWritable", "Starten: Good"]:
        assert zeile in out, zeile
    assert n["wert"] == 250 and n["status"] == "Good"
