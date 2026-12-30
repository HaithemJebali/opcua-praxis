// Gegenprobe: node-opcua liest einen Wert über den BrowsePath
const { OPCUAClient, AttributeIds, makeBrowsePath } = require("node-opcua-client");
(async () => {
  const [url, pfad] = process.argv.slice(2);
  const client = OPCUAClient.create({ endpointMustExist: false });
  await client.connect(url);
  const session = await client.createSession();
  const r = await session.translateBrowsePath(makeBrowsePath("ObjectsFolder", pfad));
  const id = r.targets[0].targetId;
  const dv = await session.read({ nodeId: id, attributeId: AttributeIds.Value });
  console.log(JSON.stringify({ nodeId: id.toString(), wert: dv.value.value, status: dv.statusCode.name }));
  await session.close(); await client.disconnect();
})().catch(e => { console.error(e.message); process.exit(1); });
