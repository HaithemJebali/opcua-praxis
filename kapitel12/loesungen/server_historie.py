"""Kapitel 12, Übung 3: der Zählerserver, der Stueck in SQLite historisiert."""
import asyncio
import sys
from datetime import timedelta

from asyncua import Server, ua
from asyncua.server.history_sql import HistorySQLite

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
DB = sys.argv[1] if len(sys.argv) > 1 else "zaehler.db"


async def main():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    speicher = HistorySQLite(DB)
    await speicher.init()
    server.iserver.history_manager.set_storage(speicher)
    ns = await server.register_namespace(NS_URI)
    station = await server.nodes.objects.add_object_with_id(ua.NodeId("Abfuellstation", ns),
                                                            ua.QualifiedName("Abfuellstation", ns))
    stueck = await station.add_variable_with_id(ua.NodeId("Abfuellstation.Stueck", ns),
                                                ua.QualifiedName("Stueck", ns), ua.Variant(0, ua.VariantType.Int32))
    async with server:
        await server.historize_node_data_change(stueck, period=timedelta(hours=1), count=0)
        n = 0
        while True:
            await asyncio.sleep(0.1)
            n += 1
            await stueck.write_value(n, ua.VariantType.Int32)


asyncio.run(main())
