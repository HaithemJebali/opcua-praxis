// Historie lesen: node historie.js URL /2:Objekt/2:Variable Sekunden_zurueck
const { OPCUAClient, makeBrowsePath } = require("node-opcua-client");
(async () => {
  const [url, pfad, sekunden] = process.argv.slice(2);
  const client = OPCUAClient.create({ endpointMustExist: false, connectionStrategy: { maxRetry: 1 } });
  await client.connect(url);
  const s = await client.createSession();
  const z = await s.translateBrowsePath(makeBrowsePath("RootFolder", "/0:Objects" + pfad));
  const ende = new Date(); const start = new Date(ende.getTime() - Number(sekunden) * 1000);
  const r = await s.readHistoryValue(z.targets[0].targetId, start, ende);
  const werte = (r.historyData && r.historyData.dataValues || []).map(dv => dv.value.value);
  console.log(JSON.stringify({ status: r.statusCode.name, anzahl: werte.length, werte }));
  await s.close(); await client.disconnect();
})().catch(e => { console.error(e.message); process.exit(1); });
