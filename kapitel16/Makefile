# Kapitel 16: Server und Client in C übersetzen.
# OPEN62541 zeigt auf den Ordner mit open62541.h und open62541.o (Amalgamation, siehe Kapitel 16).
OPEN62541 ?= ../c
CFLAGS = -O2 -Wall -I$(OPEN62541)
LDLIBS = $(OPEN62541)/open62541.o -lssl -lcrypto -lpthread

all: server client

server: server.c
	$(CC) $(CFLAGS) $< $(LDLIBS) -o $@

client: client.c
	$(CC) $(CFLAGS) $< $(LDLIBS) -o $@

clean:
	rm -f server client
