/* Gegenprobe mit open62541: liest einen Wert über einen BrowsePath.
 * Aufruf: lese <url> "2:Abfuellstation/2:Stueck" */
#include "open62541.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if(argc < 3) { fprintf(stderr, "lese <url> <pfad>\n"); return 2; }
    UA_Client *client = UA_Client_new();
    UA_ClientConfig *cc = UA_Client_getConfig(client);
    cc->logging = UA_Log_Stdout_new(UA_LOGLEVEL_FATAL);   /* nur fatale Meldungen */
    UA_ClientConfig_setDefault(cc);
    if(UA_Client_connect(client, argv[1]) != UA_STATUSCODE_GOOD) { fprintf(stderr, "keine Verbindung\n"); return 1; }

    /* Pfad zerlegen */
    char pfad[512]; strncpy(pfad, argv[2], sizeof(pfad) - 1); pfad[sizeof(pfad) - 1] = 0;
    UA_RelativePathElement elemente[16]; size_t n = 0;
    for(char *teil = strtok(pfad, "/"); teil && n < 16; teil = strtok(NULL, "/")) {
        char *doppelpunkt = strchr(teil, ':');
        UA_RelativePathElement_init(&elemente[n]);
        elemente[n].referenceTypeId = UA_NODEID_NUMERIC(0, UA_NS0ID_HIERARCHICALREFERENCES);
        elemente[n].includeSubtypes = true;
        elemente[n].targetName = UA_QUALIFIEDNAME((UA_UInt16)atoi(teil), doppelpunkt + 1);
        n++;
    }
    UA_BrowsePath bp; UA_BrowsePath_init(&bp);
    bp.startingNode = UA_NODEID_NUMERIC(0, UA_NS0ID_OBJECTSFOLDER);
    bp.relativePath.elements = elemente; bp.relativePath.elementsSize = n;
    UA_TranslateBrowsePathsToNodeIdsRequest req; UA_TranslateBrowsePathsToNodeIdsRequest_init(&req);
    req.browsePaths = &bp; req.browsePathsSize = 1;
    UA_TranslateBrowsePathsToNodeIdsResponse resp = UA_Client_Service_translateBrowsePathsToNodeIds(client, req);
    if(resp.resultsSize != 1 || resp.results[0].targetsSize < 1) { fprintf(stderr, "Pfad nicht gefunden\n"); return 1; }
    UA_NodeId id = resp.results[0].targets[0].targetId.nodeId;

    UA_ReadValueId rv; UA_ReadValueId_init(&rv);
    rv.nodeId = id; rv.attributeId = UA_ATTRIBUTEID_VALUE;
    UA_ReadRequest rreq; UA_ReadRequest_init(&rreq);
    rreq.nodesToRead = &rv; rreq.nodesToReadSize = 1;
    UA_ReadResponse rresp = UA_Client_Service_read(client, rreq);
    UA_StatusCode sc = rresp.responseHeader.serviceResult;
    UA_Variant wert; UA_Variant_init(&wert);
    if(sc == UA_STATUSCODE_GOOD && rresp.resultsSize == 1) {
        sc = rresp.results[0].hasStatus ? rresp.results[0].status : UA_STATUSCODE_GOOD;
        wert = rresp.results[0].value;
    }
    UA_String text = UA_STRING_NULL, idtext = UA_STRING_NULL;
    UA_NodeId_print(&id, &idtext);
    if(!UA_StatusCode_isBad(sc) && wert.type) {
        UA_print(UA_Variant_isScalar(&wert) ? wert.data : (void*)&wert,
                 UA_Variant_isScalar(&wert) ? wert.type : &UA_TYPES[UA_TYPES_VARIANT], &text);
        for(size_t i = 0; i < text.length; i++)   /* Anführungszeichen für JSON ersetzen */
            if(text.data[i] == '"') text.data[i] = '\'';
            else if(text.data[i] == '\n' || text.data[i] == '\t') text.data[i] = ' ';
        printf("{\"nodeId\":\"%.*s\",\"typ\":\"%s\",\"array\":%s,\"wert\":\"%.*s\",\"status\":\"%s\"}\n",
               (int)idtext.length, idtext.data, wert.type->typeName,
               UA_Variant_isScalar(&wert) ? "false" : "true",
               (int)text.length, text.data, UA_StatusCode_name(sc));
    } else {
        printf("{\"nodeId\":\"%.*s\",\"status\":\"%s\"}\n", (int)idtext.length, idtext.data, UA_StatusCode_name(sc));
    }
    UA_Client_disconnect(client); UA_Client_delete(client);
    return 0;
}
