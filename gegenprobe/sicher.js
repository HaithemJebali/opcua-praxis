// Sicher verbinden: node sicher.js URL /2:Objekt/2:Variable
// node-opcua legt beim ersten Aufruf ein eigenes Zertifikat im Ordner pki-node/ an.
const path = require("path");
const { OPCUAClient, MessageSecurityMode, SecurityPolicy, makeBrowsePath } = require("node-opcua-client");
const { OPCUACertificateManager } = require("node-opcua-certificate-manager");
(async () => {
  const [url, pfad] = process.argv.slice(2);
  const clientCertificateManager = new OPCUACertificateManager({ rootFolder: path.join(__dirname, "pki-node"),
                                                                 automaticallyAcceptUnknownCertificate: true });
  const client = OPCUAClient.create({ endpointMustExist: false, connectionStrategy: { maxRetry: 0 },
    securityMode: MessageSecurityMode.SignAndEncrypt, securityPolicy: SecurityPolicy.Basic256Sha256,
    applicationName: "Gegenprobe", clientCertificateManager });
  try {
    await client.connect(url);
    const s = await client.createSession();
    const z = await s.translateBrowsePath(makeBrowsePath("RootFolder", "/0:Objects" + pfad));
    const dv = await s.read({ nodeId: z.targets[0].targetId, attributeId: 13 });
    console.log(JSON.stringify({ ergebnis: "verbunden", wert: dv.value.value }));
    await s.close();
  } catch (e) {
    console.log(JSON.stringify({ ergebnis: "abgelehnt", fehler: e.message.split("\n")[0] }));
  }
  await client.disconnect();
})();
