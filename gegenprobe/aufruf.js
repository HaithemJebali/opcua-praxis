// Methode über Browsepfad aufrufen: node aufruf.js URL /2:Objekt /2:Methode '[{"typ":"Double","wert":1}]'
const { OPCUAClient, makeBrowsePath, DataType } = require("node-opcua-client");
(async () => {
  const [url, objPfad, methName, argsJson] = process.argv.slice(2);
  const client = OPCUAClient.create({ endpointMustExist: false, connectionStrategy: { maxRetry: 1 } });
  await client.connect(url);
  const s = await client.createSession();
  const o = await s.translateBrowsePath(makeBrowsePath("RootFolder", "/0:Objects" + objPfad));
  const m = await s.translateBrowsePath(makeBrowsePath("RootFolder", "/0:Objects" + objPfad + "/" + methName));
  const args = JSON.parse(argsJson || "[]").map(a => ({ dataType: DataType[a.typ], value: a.wert }));
  const r = await s.call({ objectId: o.targets[0].targetId, methodId: m.targets[0].targetId, inputArguments: args });
  console.log(JSON.stringify({
    status: r.statusCode.name,
    eingaenge: (r.inputArgumentResults || []).map(x => x.name),
    ausgaenge: (r.outputArguments || []).map(v => ({ typ: DataType[v.dataType], wert: v.value })),
  }));
  await s.close(); await client.disconnect();
})().catch(e => { console.error(e.message); process.exit(1); });
