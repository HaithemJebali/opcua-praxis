// Ereignisse eines Objekts abonnieren: node ereignisse.js URL /2:Objekt Sekunden Feld1 Feld2 ...
// Felder sind BrowseNames im Ereignistyp, z. B. Message, Severity, 2:Gewicht
const { OPCUAClient, makeBrowsePath, ClientSubscription, ClientMonitoredItem,
        AttributeIds, constructEventFilter, TimestampsToReturn } = require(require("path").join(__dirname, "../../gegenprobe/node_modules/node-opcua-client"));
(async () => {
  const [url, objPfad, sekunden, ...felder] = process.argv.slice(2);
  const client = OPCUAClient.create({ endpointMustExist: false, connectionStrategy: { maxRetry: 1 } });
  await client.connect(url);
  const s = await client.createSession();
  const o = await s.translateBrowsePath(makeBrowsePath("RootFolder", "/0:Objects" + objPfad));
  const sub = ClientSubscription.create(s, { requestedPublishingInterval: 100, publishingEnabled: true });
  const filter = constructEventFilter(felder);
  const item = ClientMonitoredItem.create(sub, { nodeId: o.targets[0].targetId, attributeId: AttributeIds.EventNotifier },
    { samplingInterval: 0, filter, queueSize: 100 }, TimestampsToReturn.Neither);
  item.on("changed", (werte) => {
    const e = {};
    felder.forEach((f, i) => { const v = werte[i].value; e[f] = (v && v.text !== undefined) ? v.text : v; });
    console.log(JSON.stringify({felder: werte.length, ...e}));
  });
  await new Promise(r => setTimeout(r, Number(sekunden) * 1000));
  await sub.terminate(); await s.close(); await client.disconnect();
})().catch(e => { console.error(e.message); process.exit(1); });
