"""Kapitel 11, Übung 3: der Server aus dem Kapitel, mit --ohne-speicher ohne set_storage,
mit --zaehler-lang Stueck einen Tag statt 100 Werte lang (Übung 2)."""
import asyncio
import logging
import os
import sys
from datetime import timedelta

from asyncua import Server, ua
from asyncua.server.history_sql import HistorySQLite

URL = "opc.tcp://0.0.0.0:4840/abfuellstation/"
NS_URI = "urn:beispiel:abfuellstation"
DB = next((a for a in sys.argv[1:] if not a.startswith("--")), "historie.db")


async def main():
    logging.basicConfig(level=logging.WARNING)
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    speicher = HistorySQLite(DB)
    await speicher.init()                      # Datenbankverbindung öffnen
    if "--ohne-speicher" not in sys.argv:          # Übung 3
        server.iserver.history_manager.set_storage(speicher)
    ns = await server.register_namespace(NS_URI)

    aussortiert = await server.create_custom_event_type(
        ns, "FlascheAussortiertEventType", ua.NodeIds.BaseEventType,
        [("Gewicht", ua.VariantType.Double), ("Flasche", ua.VariantType.Int32)])
    station = await server.nodes.objects.add_object(ns, "Abfuellstation")
    gewicht = await station.add_variable(ns, "Gewicht", 0.0, varianttype=ua.VariantType.Double)
    stueck = await station.add_variable(ns, "Stueck", 0, varianttype=ua.VariantType.Int32)
    generator = await server.get_event_generator(aussortiert.nodeid, station.nodeid)

    async with server:
        await server.historize_node_data_change(gewicht, period=timedelta(days=1), count=0)
        if "--zaehler-lang" in sys.argv:            # Übung 2: eine Minute Zählerstände aufheben
            await server.historize_node_data_change(stueck, period=timedelta(days=1), count=0)
        else:
            await server.historize_node_data_change(stueck, period=None, count=100)
        await server.historize_node_event(station, period=timedelta(days=1))
        flasche = 0
        while True:
            await asyncio.sleep(0.2)
            flasche += 1
            g = 490.0 + (flasche * 7) % 21          # 497, 504, 490, 497, … g
            await gewicht.write_value(float(g), ua.VariantType.Double)
            await stueck.write_value(flasche, ua.VariantType.Int32)
            if abs(g - 500.0) > 5.0:
                generator.event.Message = ua.LocalizedText(f"Flasche {flasche} aussortiert: {g} g")
                generator.event.Severity = 500
                generator.event.Gewicht = float(g)
                generator.event.Flasche = flasche
                await generator.trigger()


if __name__ == "__main__":
    asyncio.run(main())
