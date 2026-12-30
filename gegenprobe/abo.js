// Datenänderungen zählen: node abo.js URL /2:Objekt/2:Variable Sekunden Abtastung_ms [Totband_absolut]
const { OPCUAClient, makeBrowsePath, ClientSubscription, ClientMonitoredItem, AttributeIds,
        TimestampsToReturn, DataChangeFilter, DataChangeTrigger, DeadbandType } = require("node-opcua-client");
(async () => {
  const [url, pfad, sekunden, abtastung, totband] = process.argv.slice(2);
  const client = OPCUAClient.create({ endpointMustExist: false, connectionStrategy: { maxRetry: 1 } });
  await client.connect(url);
  const s = await client.createSession();
  const z = await s.translateBrowsePath(makeBrowsePath("RootFolder", "/0:Objects" + pfad));
  const sub = ClientSubscription.create(s, { requestedPublishingInterval: 500, publishingEnabled: true,
                                              requestedLifetimeCount: 100, requestedMaxKeepAliveCount: 10 });
  const filter = totband === undefined ? null : new DataChangeFilter({
    trigger: DataChangeTrigger.StatusValue, deadbandType: DeadbandType.Absolute, deadbandValue: Number(totband) });
  const item = ClientMonitoredItem.create(sub, { nodeId: z.targets[0].targetId, attributeId: AttributeIds.Value },
    { samplingInterval: Number(abtastung), filter, queueSize: 1, discardOldest: true }, TimestampsToReturn.Both);
  const werte = [];
  item.on("changed", (dv) => werte.push(dv.value.value));
  await new Promise(r => setTimeout(r, Number(sekunden) * 1000));
  console.log(JSON.stringify({ anzahl: werte.length, werte }));
  await sub.terminate(); await s.close(); await client.disconnect();
})().catch(e => { console.error(e.message); process.exit(1); });
