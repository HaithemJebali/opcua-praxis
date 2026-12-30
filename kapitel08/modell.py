"""Kapitel 8: Datentypen der Abfüllstation – eine Aufzählung und eine Struktur."""
from asyncua import ua
from asyncua.common.structures104 import new_enum, new_struct, new_struct_field

NS_URI = "urn:beispiel:abfuellstation"


async def datentypen_anlegen(server, ns):
    betriebsart = await new_enum(server, ns, "Betriebsart", ["Aus", "Hand", "Automatik"])
    rezept, _ = await new_struct(server, ns, "Rezept", [
        new_struct_field("Name", ua.NodeIds.String, description="Name des Rezepts"),
        new_struct_field("Sollgewicht", ua.NodeIds.Double, description="Sollgewicht in g"),
        new_struct_field("Toleranz", ua.NodeIds.Double, description="zulässige Abweichung in g"),
        new_struct_field("Betriebsart", betriebsart.nodeid),
        new_struct_field("Bemerkung", ua.NodeIds.String, optional=True),
    ])
    await server.load_data_type_definitions()
    return betriebsart, rezept
