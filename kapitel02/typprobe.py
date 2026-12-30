import asyncio
from asyncua import Server, ua
async def main():
    s = Server(); await s.init(); ns = await s.register_namespace("x")
    for name, wert, vt in [("a", 0, None), ("b", 0.5, None), ("c", True, None), ("d", "x", None), ("e", 0, ua.VariantType.Int32)]:
        kw = {"varianttype": vt} if vt else {}
        v = await s.nodes.objects.add_variable(ns, name, wert, **kw)
        dt = await s.get_node(await v.read_data_type()).read_browse_name()
        print(repr(wert), vt.name if vt else "-", "->", dt.Name)
asyncio.run(main())
