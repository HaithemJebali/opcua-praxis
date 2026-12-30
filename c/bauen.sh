#!/bin/sh
# open62541 1.5.11 als Amalgamation bauen (Kapitel 16) und die Gegenprobe-Programme übersetzen.
# Braucht git, CMake, einen C-Compiler, Python 3 und die Entwicklerdateien von OpenSSL.
set -e
cd "$(dirname "$0")"
if [ ! -f open62541.o ]; then
  rm -rf build-open62541
  git clone --branch v1.5.11 --depth 1 https://github.com/open62541/open62541.git build-open62541
  cmake -S build-open62541 -B build-open62541/build -DCMAKE_BUILD_TYPE=Release -DUA_ENABLE_AMALGAMATION=ON \
        -DUA_ENABLE_ENCRYPTION=OPENSSL -DUA_ENABLE_PUBSUB=ON
  cmake --build build-open62541/build --target open62541-amalgamation
  cp build-open62541/build/open62541.c build-open62541/build/open62541.h .
  gcc -O2 -c open62541.c -o open62541.o
fi
gcc -O2 -Wall -I. lese.c open62541.o -lssl -lcrypto -lpthread -o lese
gcc -O2 -Wall -I. pubsub_empfang.c open62541.o -lssl -lcrypto -lpthread -o pubsub_empfang
gcc -O2 -Wall -I. -DWRITER_ID=2 pubsub_empfang.c open62541.o -lssl -lcrypto -lpthread \
    -o ../kapitel15/loesungen/pubsub_empfang_writer2
echo "fertig"
