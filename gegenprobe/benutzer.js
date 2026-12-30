// Als Benutzer anmelden und einen Double-Wert schreiben:
// node benutzer.js URL Benutzer Passwort NodeId Wert
const path = require("path");
const { OPCUAClient, MessageSecurityMode, SecurityPolicy, UserTokenType, DataType } = require("node-opcua-client");
const { OPCUACertificateManager } = require("node-opcua-certificate-manager");
(async () => {
  const [url, benutzer, passwort, nodeId, wert] = process.argv.slice(2);
  const clientCertificateManager = new OPCUACertificateManager({ rootFolder: path.join(__dirname, "pki-node"),
                                                                 automaticallyAcceptUnknownCertificate: true });
  const client = OPCUAClient.create({ endpointMustExist: false, connectionStrategy: { maxRetry: 0 },
    securityMode: MessageSecurityMode.SignAndEncrypt, securityPolicy: SecurityPolicy.Basic256Sha256,
    applicationName: "Gegenprobe", clientCertificateManager });
  await client.connect(url);
  let s;
  try {
    s = await client.createSession({ type: UserTokenType.UserName, userName: benutzer, password: passwort });
  } catch (e) {
    console.log(JSON.stringify({ anmeldung: "abgelehnt", fehler: e.message.split("\n")[0] }));
    await client.disconnect(); return;
  }
  const r = await s.write({ nodeId, attributeId: 13, value: { value: { dataType: DataType.Double, value: Number(wert) } } });
  console.log(JSON.stringify({ anmeldung: "ok", schreiben: r.name }));
  await s.close(); await client.disconnect();
})().catch(e => { console.log(JSON.stringify({ fehler: e.message.split("\n")[0] })); process.exit(0); });
