"""Kapitel 8: eine NodeSet-Datei gegen das Schema der OPC Foundation prüfen.

Aufruf: python3 nodeset_pruefen.py datei.xml UANodeSet.xsd [--reparieren]
"""
import sys

from lxml import etree

NS = "{http://opcfoundation.org/UA/2011/03/UANodeSet.xsd}"


def main():
    datei, schema_datei = sys.argv[1], sys.argv[2]
    schema = etree.XMLSchema(etree.parse(schema_datei))
    doc = etree.parse(datei)
    if "--reparieren" in sys.argv:
        # asyncua schreibt IsOptional an <Definition>; das Schema kennt es nur an <Field>
        for d in doc.iter(f"{NS}Definition"):
            d.attrib.pop("IsOptional", None)
        doc.write(datei, xml_declaration=True, encoding="utf-8")
    if schema.validate(doc):
        print(f"{datei}: gültig")
        return 0
    for fehler in schema.error_log:
        print(f"{datei}:{fehler.line}: {fehler.message}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
