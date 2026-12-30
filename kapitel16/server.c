/* Kapitel 16: die Abfüllstation als OPC-UA-Server in C mit open62541.
 * Übersetzen: gcc -O2 server.c ../c/open62541.o -I../c -o server -lssl -lcrypto -lpthread */
#include "open62541.h"
#include <stdlib.h>

#define NS_URI "urn:beispiel:abfuellstation"

static UA_UInt16 ns;
static UA_Int32 stueck = 0;
static UA_Boolean station_laeuft = false;
static UA_Double sollgewicht = 500.0;

/* Wird alle 100 ms aufgerufen: zählt eine Flasche, wenn die Station läuft */
static void takt(UA_Server *server, void *daten) {
    (void)daten;
    if(!station_laeuft)
        return;
    stueck++;
    UA_Variant v;
    UA_Variant_setScalar(&v, &stueck, &UA_TYPES[UA_TYPES_INT32]);
    UA_Server_writeValue(server, UA_NODEID_STRING(ns, "Abfuellstation.Stueck"), v);
}

/* Datenquelle für Sollgewicht: der Server fragt bei jedem Lesen und Schreiben hier nach */
static UA_StatusCode soll_lesen(UA_Server *server, const UA_NodeId *sessionId, void *sessionContext,
                                const UA_NodeId *nodeId, void *nodeContext, UA_Boolean sourceTimeStamp,
                                const UA_NumericRange *range, UA_DataValue *dv) {
    (void)server; (void)sessionId; (void)sessionContext; (void)nodeId; (void)nodeContext;
    (void)sourceTimeStamp; (void)range;
    UA_Variant_setScalarCopy(&dv->value, &sollgewicht, &UA_TYPES[UA_TYPES_DOUBLE]);
    dv->hasValue = true;
    return UA_STATUSCODE_GOOD;
}

static UA_StatusCode soll_schreiben(UA_Server *server, const UA_NodeId *sessionId, void *sessionContext,
                                    const UA_NodeId *nodeId, void *nodeContext,
                                    const UA_NumericRange *range, const UA_DataValue *dv) {
    (void)server; (void)sessionId; (void)sessionContext; (void)nodeId; (void)nodeContext; (void)range;
    if(!dv->hasValue || !UA_Variant_hasScalarType(&dv->value, &UA_TYPES[UA_TYPES_DOUBLE]))
        return UA_STATUSCODE_BADTYPEMISMATCH;
    UA_Double neu = *(UA_Double *)dv->value.data;
    if(neu < 10.0 || neu > 1000.0)
        return UA_STATUSCODE_BADOUTOFRANGE;          /* der Server lehnt ab, der Wert bleibt */
    sollgewicht = neu;
    return UA_STATUSCODE_GOOD;
}

/* Methode Starten: setzt den Zustand, lehnt ab, wenn die Station schon läuft */
static UA_StatusCode starten(UA_Server *server, const UA_NodeId *sessionId, void *sessionContext,
                             const UA_NodeId *methodId, void *methodContext,
                             const UA_NodeId *objectId, void *objectContext,
                             size_t inputSize, const UA_Variant *input,
                             size_t outputSize, UA_Variant *output) {
    (void)server; (void)sessionId; (void)sessionContext; (void)methodId; (void)methodContext;
    (void)objectId; (void)objectContext; (void)inputSize; (void)input; (void)outputSize; (void)output;
    if(station_laeuft)
        return UA_STATUSCODE_BADINVALIDSTATE;
    station_laeuft = true;
    return UA_STATUSCODE_GOOD;
}

static void variable(UA_Server *server, const char *id, const char *name, const UA_DataType *typ,
                     void *wert, UA_Byte zugriff) {
    UA_VariableAttributes a = UA_VariableAttributes_default;
    UA_Variant_setScalar(&a.value, wert, typ);
    a.dataType = typ->typeId;
    a.valueRank = UA_VALUERANK_SCALAR;
    a.accessLevel = zugriff;
    a.displayName = UA_LOCALIZEDTEXT("de-DE", (char *)name);
    UA_StatusCode sc = UA_Server_addVariableNode(server, UA_NODEID_STRING(ns, (char *)id),
        UA_NODEID_STRING(ns, "Abfuellstation"), UA_NS0ID(HASCOMPONENT),
        UA_QUALIFIEDNAME(ns, (char *)name), UA_NS0ID(BASEDATAVARIABLETYPE), a, NULL, NULL);
    if(sc != UA_STATUSCODE_GOOD) {
        fprintf(stderr, "Variable %s: %s\n", name, UA_StatusCode_name(sc));
        exit(1);
    }
}

int main(void) {
    UA_Server *server = UA_Server_new();                 /* Port 4840, Endpunkt ohne Sicherheit */
    ns = UA_Server_addNamespace(server, NS_URI);

    UA_ObjectAttributes oa = UA_ObjectAttributes_default;
    oa.displayName = UA_LOCALIZEDTEXT("de-DE", "Abfuellstation");
    UA_Server_addObjectNode(server, UA_NODEID_STRING(ns, "Abfuellstation"), UA_NS0ID(OBJECTSFOLDER),
                            UA_NS0ID(ORGANIZES), UA_QUALIFIEDNAME(ns, "Abfuellstation"),
                            UA_NS0ID(BASEOBJECTTYPE), oa, NULL, NULL);

    variable(server, "Abfuellstation.Stueck", "Stueck", &UA_TYPES[UA_TYPES_INT32], &stueck,
             UA_ACCESSLEVELMASK_READ);

    UA_VariableAttributes sa = UA_VariableAttributes_default;
    sa.dataType = UA_TYPES[UA_TYPES_DOUBLE].typeId;
    sa.valueRank = UA_VALUERANK_SCALAR;
    sa.accessLevel = UA_ACCESSLEVELMASK_READ | UA_ACCESSLEVELMASK_WRITE;
    sa.displayName = UA_LOCALIZEDTEXT("de-DE", "Sollgewicht");
    UA_CallbackValueSource quelle = {soll_lesen, soll_schreiben};
    UA_Server_addCallbackValueSourceVariableNode(server, UA_NODEID_STRING(ns, "Abfuellstation.Sollgewicht"),
        UA_NODEID_STRING(ns, "Abfuellstation"), UA_NS0ID(HASCOMPONENT),
        UA_QUALIFIEDNAME(ns, "Sollgewicht"), UA_NS0ID(BASEDATAVARIABLETYPE), sa, quelle, NULL, NULL);

    UA_MethodAttributes ma = UA_MethodAttributes_default;
    ma.displayName = UA_LOCALIZEDTEXT("de-DE", "Starten");
    ma.executable = true;
    ma.userExecutable = true;
    UA_Server_addMethodNode(server, UA_NODEID_STRING(ns, "Abfuellstation.Starten"),
                            UA_NODEID_STRING(ns, "Abfuellstation"), UA_NS0ID(HASCOMPONENT),
                            UA_QUALIFIEDNAME(ns, "Starten"), ma, starten, 0, NULL, 0, NULL, NULL, NULL);

    UA_Server_addRepeatedCallback(server, takt, NULL, 100.0, NULL);
    UA_StatusCode sc = UA_Server_runUntilInterrupt(server);
    UA_Server_delete(server);
    return sc == UA_STATUSCODE_GOOD ? 0 : 1;
}
