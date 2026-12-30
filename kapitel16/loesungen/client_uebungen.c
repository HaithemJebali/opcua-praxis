/* Kapitel 16, Übungen 1 und 3: Starten, Stückzähler abonnieren, Stoppen. */
#include "open62541.h"
#include <stdio.h>

static int meldungen = 0;
static UA_Int32 letzter = -1;

/* Client eine Zeit lang arbeiten lassen: Publish-Antworten kommen nur in run_iterate an */
static void laufen(UA_Client *client, int millisekunden) {
    UA_DateTime ende = UA_DateTime_nowMonotonic() + (UA_DateTime)millisekunden * UA_DATETIME_MSEC;
    while(UA_DateTime_nowMonotonic() < ende)
        UA_Client_run_iterate(client, 50);
}

static void geaendert(UA_Client *client, UA_UInt32 subId, void *subContext,
                      UA_UInt32 monId, void *monContext, UA_DataValue *wert) {
    (void)client; (void)subId; (void)subContext; (void)monId; (void)monContext;
    if(wert->hasValue && UA_Variant_hasScalarType(&wert->value, &UA_TYPES[UA_TYPES_INT32])) {
        meldungen++;
        letzter = *(UA_Int32 *)wert->value.data;
    }
}

int main(int argc, char **argv) {
    const char *url = argc > 1 ? argv[1] : "opc.tcp://localhost:4840";
    UA_Client *client = UA_Client_new();
    UA_ClientConfig *cc = UA_Client_getConfig(client);
    cc->logging = UA_Log_Stdout_new(UA_LOGLEVEL_ERROR);
    UA_ClientConfig_setDefault(cc);
    if(UA_Client_connect(client, url) != UA_STATUSCODE_GOOD)
        return 1;
    UA_UInt16 ns = 0;
    UA_String uri = UA_STRING("urn:beispiel:abfuellstation");
    UA_Client_NamespaceGetIndex(client, &uri, &ns);
    UA_NodeId station = UA_NODEID_STRING(ns, "Abfuellstation");

    /* Abonnement: Meldeintervall 500 ms, Stückzähler mit Abtastung 100 ms */
    UA_CreateSubscriptionRequest anfrage = UA_CreateSubscriptionRequest_default();
    anfrage.requestedPublishingInterval = 500.0;
    UA_CreateSubscriptionResponse abo = UA_Client_Subscriptions_create(client, anfrage, NULL, NULL, NULL);
    printf("Subscription: %s\n", UA_StatusCode_name(abo.responseHeader.serviceResult));
    UA_MonitoredItemCreateRequest item =
        UA_MonitoredItemCreateRequest_default(UA_NODEID_STRING(ns, "Abfuellstation.Stueck"));
    item.requestedParameters.samplingInterval = 100.0;
    item.requestedParameters.queueSize = 10;
    UA_MonitoredItemCreateResult mi = UA_Client_MonitoredItems_createDataChange(
        client, abo.subscriptionId, UA_TIMESTAMPSTORETURN_BOTH, item, NULL, geaendert, NULL);
    printf("MonitoredItem: %s\n", UA_StatusCode_name(mi.statusCode));

    UA_StatusCode sc = UA_Client_call(client, station, UA_NODEID_STRING(ns, "Abfuellstation.Starten"),
                                      0, NULL, NULL, NULL);
    printf("Starten: %s\n", UA_StatusCode_name(sc));
    laufen(client, 2000);
    printf("nach 2 s: %d Meldungen, zuletzt Stueck %d\n", meldungen, letzter);
    sc = UA_Client_call(client, station, UA_NODEID_STRING(ns, "Abfuellstation.Stoppen"), 0, NULL, NULL, NULL);
    printf("Stoppen: %s\n", UA_StatusCode_name(sc));
    laufen(client, 1000);                                 /* noch unterwegs: Meldungen aus dem letzten Intervall */
    int vorher = meldungen;
    UA_Int32 stand = letzter;
    laufen(client, 2000);
    printf("nach Stoppen: zuletzt Stueck %d, in den 2 s danach %d Meldungen\n", stand, meldungen - vorher);

    UA_Client_disconnect(client);
    UA_Client_delete(client);
    return 0;
}
