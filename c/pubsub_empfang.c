/* Kapitel 15: open62541 empfängt die PubSub-Nachrichten der Abfüllstation.
 *
 * Aufruf: ./pubsub_empfang opc.udp://239.0.0.1:4850 Sekunden
 * Gibt für jeden neuen Stückzählerstand eine JSON-Zeile aus. */
#include "open62541.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#ifndef WRITER_ID
#define WRITER_ID 1                                       /* Kapitel 15, Übung 4: mit -DWRITER_ID=2 übersetzen */
#endif

static UA_NodeId verbindung, lesegruppe, leser;
static UA_NodeId ziele[3];

static void feld(UA_FieldMetaData *f, const char *name, const UA_DataType *typ, UA_Byte builtin) {
    UA_FieldMetaData_init(f);
    f->name = UA_STRING_ALLOC(name);
    UA_NodeId_copy(&typ->typeId, &f->dataType);
    f->builtInType = builtin;
    f->valueRank = -1;                                    /* Skalar */
}

int main(int argc, char **argv) {
    const char *url = argc > 1 ? argv[1] : "opc.udp://239.0.0.1:4850";
    int sekunden = argc > 2 ? atoi(argv[2]) : 5;

    UA_Server *server = UA_Server_new();
    UA_ServerConfig *cfg = UA_Server_getConfig(server);
    UA_ServerConfig_setMinimal(cfg, 4842, NULL);          /* eigener TCP-Port, 4840 hat der Publisher */
    cfg->logging = UA_Log_Stdout_new(UA_LOGLEVEL_ERROR);

    /* Verbindung: UDP mit UADP-Kodierung */
    UA_NetworkAddressUrlDataType adresse = {UA_STRING_NULL, UA_STRING((char *)url)};
    UA_PubSubConnectionConfig vc;
    memset(&vc, 0, sizeof(vc));
    vc.name = UA_STRING("Empfang");
    vc.transportProfileUri = UA_STRING("http://opcfoundation.org/UA-Profile/Transport/pubsub-udp-uadp");
    UA_Variant_setScalar(&vc.address, &adresse, &UA_TYPES[UA_TYPES_NETWORKADDRESSURLDATATYPE]);
    vc.publisherId.idType = UA_PUBLISHERIDTYPE_UINT16;
    vc.publisherId.id.uint16 = 30;
    UA_Server_addPubSubConnection(server, &vc, &verbindung);

    UA_ReaderGroupConfig gc;
    memset(&gc, 0, sizeof(gc));
    gc.name = UA_STRING("Lesegruppe");
    UA_Server_addReaderGroup(server, verbindung, &gc, &lesegruppe);

    /* DataSetReader: filtert nach PublisherId, WriterGroupId und DataSetWriterId */
    UA_DataSetReaderConfig rc;
    memset(&rc, 0, sizeof(rc));
    rc.name = UA_STRING("Abfuelldaten-Reader");
    rc.publisherId.idType = UA_PUBLISHERIDTYPE_UINT16;
    rc.publisherId.id.uint16 = 10;
    rc.writerGroupId = 100;
    rc.dataSetWriterId = WRITER_ID;
    UA_DataSetMetaDataType *meta = &rc.dataSetMetaData;
    UA_DataSetMetaDataType_init(meta);
    meta->name = UA_STRING("Abfuelldaten");
    meta->fieldsSize = 3;
    meta->fields = (UA_FieldMetaData *)UA_Array_new(3, &UA_TYPES[UA_TYPES_FIELDMETADATA]);
    feld(&meta->fields[0], "Stueck", &UA_TYPES[UA_TYPES_INT32], UA_NS0ID_INT32);
    feld(&meta->fields[1], "Gewicht", &UA_TYPES[UA_TYPES_DOUBLE], UA_NS0ID_DOUBLE);
    feld(&meta->fields[2], "Laeuft", &UA_TYPES[UA_TYPES_BOOLEAN], UA_NS0ID_BOOLEAN);
    UA_Server_addDataSetReader(server, lesegruppe, &rc, &leser);

    /* Zielvariablen im eigenen Adressraum */
    UA_FieldTargetDataType t[3];
    for(size_t i = 0; i < 3; i++) {
        UA_VariableAttributes va = UA_VariableAttributes_default;
        va.displayName = UA_LOCALIZEDTEXT("de-DE", (char *)meta->fields[i].name.data);
        va.dataType = meta->fields[i].dataType;
        UA_Server_addVariableNode(server, UA_NODEID_NULL,
                                  UA_NS0ID(OBJECTSFOLDER), UA_NS0ID(ORGANIZES),
                                  UA_QUALIFIEDNAME(1, (char *)meta->fields[i].name.data),
                                  UA_NS0ID(BASEDATAVARIABLETYPE), va, NULL, &ziele[i]);
        UA_FieldTargetDataType_init(&t[i]);
        t[i].attributeId = UA_ATTRIBUTEID_VALUE;
        t[i].targetNodeId = ziele[i];
    }
    UA_Server_DataSetReader_createTargetVariables(server, leser, 3, t);
    UA_Server_enableAllPubSubComponents(server);

    UA_Server_run_startup(server);
    time_t ende = time(NULL) + sekunden;
    UA_Int32 letzter = -1;
    while(time(NULL) < ende) {
        UA_Server_run_iterate(server, true);
        UA_Variant s, g, l;
        UA_Variant_init(&s); UA_Variant_init(&g); UA_Variant_init(&l);
        UA_Server_readValue(server, ziele[0], &s);
        UA_Server_readValue(server, ziele[1], &g);
        UA_Server_readValue(server, ziele[2], &l);
        if(UA_Variant_hasScalarType(&s, &UA_TYPES[UA_TYPES_INT32]) &&
           UA_Variant_hasScalarType(&g, &UA_TYPES[UA_TYPES_DOUBLE]) &&
           UA_Variant_hasScalarType(&l, &UA_TYPES[UA_TYPES_BOOLEAN])) {
            UA_Int32 st = *(UA_Int32 *)s.data;
            if(st != letzter) {
                printf("{\"stueck\": %d, \"gewicht\": %.1f, \"laeuft\": %s}\n", st,
                       *(UA_Double *)g.data, *(UA_Boolean *)l.data ? "true" : "false");
                fflush(stdout);
                letzter = st;
            }
        }
        UA_Variant_clear(&s); UA_Variant_clear(&g); UA_Variant_clear(&l);
    }
    UA_Server_run_shutdown(server);
    UA_Server_delete(server);
    return 0;
}
