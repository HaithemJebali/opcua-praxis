import asyncio
from asyncua import Client, ua
async def main():
    async with Client("opc.tcp://localhost:4840/abfuellstation/") as c:
        for nid in ["i=84", "i=85", "i=86", "i=87", "i=2253", "i=2256"]:
            n = c.get_node(ua.NodeId.from_string(nid))
            print(nid, (await n.read_browse_name()).Name, (await n.read_node_class()).name)
        root = c.nodes.root
        print([ (await k.read_browse_name()).Name for k in await root.get_children()])
        st = c.get_node(ua.NodeId.from_string("i=2256"))
        print("ServerStatus.State:", (await st.read_value()).State.name)
        print([m.name for m in ua.NodeClass])
        print([a.name for a in ua.AttributeIds][:30])
        g = c.get_node(ua.NodeId.from_string("ns=2;i=5"))
        for a in ["NodeId","NodeClass","BrowseName","DisplayName","Description","Value","DataType","AccessLevel"]:
            dv = await g.read_attribute(getattr(ua.AttributeIds, a))
            print(" ", a, dv.Value.Value)
asyncio.run(main())
