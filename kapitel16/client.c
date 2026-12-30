/* Kapitel 16: ein OPC-UA-Client in C – starten, Sollgewicht schreiben, zählen.
 * Übersetzen: gcc -O2 client.c ../c/open62541.o -I../c -o client -lssl -lcrypto -lpthread */
#include "open62541.h"
#include <stdio.h>
#include <unistd.h>

int main(int argc, char **argv) {
    const char *url = argc > 1 ? argv[1] : "opc.tcp://localhost:4840";
    UA_Client *client = UA_Client_new();
    UA_ClientConfig *cc = UA_Client_getConfig(client);
    cc->logging = UA_Log_Stdout_new(UA_LOGLEVEL_ERROR);
    UA_ClientConfig_setDefault(cc);
    UA_StatusCode sc = UA_Client_connect(client, url);
    if(sc != UA_STATUSCODE_GOOD) {
        printf("Verbindung: %s\n", UA_StatusCode_name(sc));
        return 1;
    }

    /* Namensraum über den URI suchen, nicht fest eintragen */
    UA_UInt16 ns = 0;
    UA_String uri = UA_STRING("urn:beispiel:abfuellstation");
    sc = UA_Client_NamespaceGetIndex(client, &uri, &ns);
    printf("Namensraum: %u (%s)\n", ns, UA_StatusCode_name(sc));

    UA_NodeId station = UA_NODEID_STRING(ns, "Abfuellstation");
    UA_NodeId methode = UA_NODEID_STRING(ns, "Abfuellstation.Starten");
    UA_NodeId stueck = UA_NODEID_STRING(ns, "Abfuellstation.Stueck");
    UA_NodeId soll = UA_NODEID_STRING(ns, "Abfuellstation.Sollgewicht");

    for(int i = 0; i < 2; i++) {
        sc = UA_Client_call(client, station, methode, 0, NULL, NULL, NULL);
        printf("Starten: %s\n", UA_StatusCode_name(sc));
    }

    UA_Double werte[] = {330.0, 5000.0};
    for(int i = 0; i < 2; i++) {
        UA_Variant v;
        UA_Variant_setScalar(&v, &werte[i], &UA_TYPES[UA_TYPES_DOUBLE]);
        sc = UA_Client_writeValueAttribute(client, soll, &v);
        printf("Sollgewicht %.0f schreiben: %s\n", werte[i], UA_StatusCode_name(sc));
    }
    UA_Variant v;
    UA_Variant_init(&v);
    UA_Client_readValueAttribute(client, soll, &v);
    printf("Sollgewicht jetzt: %.1f\n", *(UA_Double *)v.data);
    UA_Variant_clear(&v);

    UA_Int32 vorher = 0, nachher = 0;
    UA_Client_readValueAttribute(client, stueck, &v);
    vorher = *(UA_Int32 *)v.data;
    UA_Variant_clear(&v);
    sleep(1);
    UA_Client_readValueAttribute(client, stueck, &v);
    nachher = *(UA_Int32 *)v.data;
    UA_Variant_clear(&v);
    printf("Stueck in 1 s: %d -> %d\n", vorher, nachher);

    UA_Client_disconnect(client);
    UA_Client_delete(client);
    return 0;
}
