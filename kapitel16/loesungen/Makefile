# Kapitel 16, Lösungen: wie das Makefile des Kapitels
OPEN62541 ?= ../../c
CFLAGS = -O2 -Wall -I$(OPEN62541)
LDLIBS = $(OPEN62541)/open62541.o -lssl -lcrypto -lpthread

all: server_uebungen client_uebungen

server_uebungen: server_uebungen.c
	$(CC) $(CFLAGS) $< $(LDLIBS) -o $@

client_uebungen: client_uebungen.c
	$(CC) $(CFLAGS) $< $(LDLIBS) -o $@

clean:
	rm -f server_uebungen client_uebungen
