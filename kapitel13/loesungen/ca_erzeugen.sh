#!/bin/sh
# Kapitel 13, Übung 4: eine kleine Zertifizierungsstelle und ein von ihr ausgestelltes Client-Zertifikat
set -e
cd "$(dirname "$0")"
mkdir -p ca vertraut_ca
cd ca
# 1. Die Stelle: Schlüssel und selbstsigniertes Zertifikat, das Zertifikate ausstellen darf
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.pem -out ca.crt -days 365 \
  -subj "/C=DE/O=Beispiel Abfuelltechnik/CN=Beispiel CA" \
  -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign"
# 2. Der Client: Schlüssel und Antrag
openssl req -newkey rsa:2048 -nodes -keyout client.pem -out client.csr \
  -subj "/C=DE/O=Beispiel Abfuelltechnik/CN=ca-client"
# 3. Die Stelle stellt das Zertifikat aus, mit ApplicationUri und Verwendungszwecken für OPC UA
cat > client.ext <<EXT
basicConstraints=CA:FALSE
keyUsage=critical,digitalSignature,nonRepudiation,keyEncipherment,dataEncipherment
extendedKeyUsage=clientAuth
subjectAltName=URI:urn:beispiel:ca-client
EXT
openssl x509 -req -in client.csr -CA ca.crt -CAkey ca.pem -CAcreateserial -out client.crt -days 365 \
  -extfile client.ext
openssl x509 -in client.crt -outform der -out client.der
# 4. Nur das Zertifikat der Stelle kommt in den Ordner des Servers
openssl x509 -in ca.crt -outform der -out ../vertraut_ca/ca.der
openssl verify -CAfile ca.crt client.crt
