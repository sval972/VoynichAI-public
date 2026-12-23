_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E791 — Both fixed shelfmark queries identify the same modern catalogue record

17 October 2026. CLOSED. Registration `771a9278b`; producer and separate checker
freeze `44e1adbbd`, before either request. P0 scoped provenance PASS.

## Plain-language explanation

**Question.** Do the two previously fixed locator strings identify a record when
searched in the library's observed shelfmark field, rather than its title field?

**Approach.** Registered two exact searches, returning title, shelfmark and
catalogue-reference metadata. Qualified and froze both implementations before
requesting either response. Retained raw bytes, checksums and request receipts;
the separate checker reconstructed the source gate, URLs, schemas and order.

**Finding.** Both responses contain one record: collection `/plutei`, pointer
607275, shelfmark `Plut.30.29`, title `Hugonis Satiliensis geomantia et alia
aliorum opera`. These are two query returns of the same catalogue record, not
two independent witnesses. E790's negative title queries remain negative.

**Limitations.** The result does not establish that this is Rose's old Florentine
witness, that a shorthand treatise is present, or that complete productive rules
survive. The visible title names geomancy and other works; it does not itself
name the shorthand work. The provider document states a 100-byte maximum per
returned field, but the retained `relati` value exceeds that size. The actual
record is preserved without truncation or repair; the cause and tenant version
are unknown. No manuscript image or text body was requested. No language, actual
key, translation or decipherment is established.

**Next step.** Separately register one descriptive-metadata request for the
literal pointer. Assess the catalogue's identity and contents claims before
requesting any page structure or image. Rose's old-to-modern mapping remains
explicitly unverified. The no-lead closure rule was not triggered.

## Actual records and provenance

Exactly two GETs, with fixed logical terms `Plut.30.29` and `Plut. 30.29`, in
that order. Search field `subjec` was selected from E790 raw row 12, exactly
`Segnatura`/`subjec`; collection token was E789 row 9's literal secondary alias.
Field uniqueness and source schemas passed before execution. All exact URLs,
source selection, UTC times, headers, owned PIDs and receipts are under
`results/E791/v1/run/`. Both responses were HTTP200, complete application/json,
615 bytes each (1,230 total), with original pager start `"1"`, maxrecs `"20"`,
total integer 1. Original entities and separate error graphs are retained under
`data/raw/external_methods/E791/`; full SHA256 values are in receipts and seal.

Each raw record also contains filetype `cpd`, parentobject -1, find `607276.cpd`,
and a Bandini *Catalogus codicum Latinorum* reference naming Tomus 2, with literal
`{IT\ICCU\RAVE\006303} {{55}}`. None of these strings was dereferenced, treated
as a page pointer or converted into a manuscript-content claim. All raw fields,
types, order and cross-query copies remain separate. The derived ledger indexes
only its declared fields; raw source remains authoritative. No general search
semantics, complete catalogue coverage or permanent access right is established.

P1 **COMPLETE_JSON_ENTITY_ONLY**; P2 **QUERY_METADATA_SCHEMA_ONLY**; P3
**MODERN_LOCATOR_METADATA_LEAD_ONLY** for both returns. Old-to-modern mapping
**UNVERIFIED**; witness identity false. Metadata is DEVELOPMENT exposure only.
Zero item, OCR, vocabulary, full-text, image, browser, script, manifest, native or
protected-body requests. Holdouts and earlier exposure qualifications persist.

## Verification

`results/E791/v1/independent_audit.json` reports
**PASS_SCOPED_FINAL_SHELFMARK_LOOKUP / PASS_SCOPED_PROVENANCE**, 102 frozen
bindings, two network starts, source/URI/schema/shelfmark checks, raw bytes and
hashes, ordered process chronology and clean guards. Parent runtime 1.983825
seconds; all owned children ended. No retry, redirect, credentials, cookies,
proxy, range request or TLS change. No Disk154/NTFS140 or stop reason occurred.

Before source, 12 source-gate, eight invalid-URI, 16 query, ten body and seven
synthetic scheduling/stop cases passed. Matching title alone is explicitly
insufficient; shelfmark punctuation, spaces and original types are preserved.
Old E790 HTTP/strict-JSON/pager fixtures, E789 actual-process timeout controls
and OP005 retention qualification are reused by hash. Finite controls do not
prove every wire behavior, historical truth or adequate source interpretation.
not external peer review or independent human reading.
