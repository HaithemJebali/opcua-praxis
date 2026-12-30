import asyncio, uuid
from asyncua import Client, Server, ua
async def main():
    s = Server(); await s.init(); s.set_endpoint("opc.tcp://0.0.0.0:4842/p/")
    ns = await s.register_namespace("http://example.org/abfuellstation")
    print("app uri:", s.get_application_uri() if hasattr(s,'get_application_uri') else s.application_uri if hasattr(s,'application_uri') else '?')
    v = await s.nodes.objects.add_variable(ns, "W", 1.0, varianttype=ua.VariantType.Double)
    w = await s.nodes.objects.add_variable(ns, "W2", 1.0, varianttype=ua.VariantType.Double)
    await w.set_writable()
    for nid in [ua.NodeId(5, ns), ua.NodeId("Waage.Gewicht", ns), ua.NodeId(uuid.UUID("12345678-1234-5678-1234-567812345678"), ns), ua.NodeId(b"\x01\x02", ns)]:
        print(nid.NodeIdType.name, nid.to_string())
    async with s:
        async with Client("opc.tcp://localhost:4842/p/") as c:
            print("Index:", await c.get_namespace_index("http://example.org/abfuellstation"))
            for name in ["W", "W2"]:
                n = await c.nodes.objects.get_child_from_string(f"2:{name}")
                try:
                    await n.write_value(2.0, ua.VariantType.Double); print(name, "geschrieben", await n.read_value())
                except Exception as e: print(name, type(e).__name__)
                print(name, "AccessLevel", (await n.read_attribute(ua.AttributeIds.AccessLevel)).Value.Value, "UserAccessLevel", (await n.read_attribute(ua.AttributeIds.UserAccessLevel)).Value.Value)
            ns_arr = await c.get_namespace_array(); print(ns_arr[1])
asyncio.run(main())
