_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E790 — Field metadata admitted; both fixed title queries return zero records

17 October 2026. CLOSED. Registration `1dc78c3f5`; code freeze `1f81ca7ee`,
before all three requests. P0 scoped provenance PASS. No item was requested.

## Plain-language explanation

**Question.** Can the library's catalogue interface use the exact Plutei token
from E789, and do two fixed modern shelfmark strings identify a record through
the title field? The relationship between Rose's old `cod. Laurent. XXX 29`
reference and modern `Plut.30.29` remains a hypothesis.

**Approach.** Registered one field-list request followed, only if its gate passed,
by two fixed title searches. Qualified the producer and a separate checker on
synthetic inputs, committed their freeze, then retained each response byte for
byte. The checker reconstructed the requests, schemas, source selection and
process order from retained artifacts.

**Finding.** All three responses were complete JSON. The field list has 22
entries and exactly one literal `title` field. Both searches, `Plut.30.29` and
`Plut. 30.29`, returned an empty records list and reported total zero. The source
also names a separate `Segnatura` field with nickname `subjec` at row 12.

**Limitations.** Zero title-search results do not demonstrate manuscript absence,
correct query interpretation or an incorrect old-to-modern shelfmark mapping.
The shelfmark may be stored separately. Field configuration and visibility values
were preserved without interpreting them as permissions. No historical witness,
author, date, complete shorthand rules, actual key or decipherment is established.
peer review or an independent human reading.

**Next step.** Register a final bounded test of the same two locator strings in
the now-observed shelfmark field, returning only descriptive catalogue metadata.
Preserve this negative result. If that test produces no qualified lead, close
this fixed-locator catalogue lookup family without query variants or browsing.

## Results and scope

The literal E789 secondary alias `plutei` was selected from raw row 9, with no
slash stripping, path inference or fallback. The exact three URLs, UTC times,
headers, owned parent/child PIDs and transfer receipts are preserved under
`results/E790/v1/run/`. All three HTTP statuses were 200 with application/json.
The field gate passed before either query was launched. No redirect, retry,
credentials, cookie, proxy, range request or TLS modification was used.

The field response contains 3,566 bytes; the two query responses contain 61 bytes
each, for 3,688 entity bytes total. Original entities and separate empty error
graphs are under `data/raw/external_methods/E790/`; their complete SHA256 values
are recorded in the receipts and independent audit. Raw records preserve all
fields, order, types, duplicate possibilities and unknown configuration values.
Both query pagers retain start `"1"`, maxrecs `"20"` and integer total `0`.

P1 is **COMPLETE_JSON_ENTITY_ONLY** for each response. P2 is **FIELD_SCHEMA_ONLY**
and twice **QUERY_METADATA_SCHEMA_ONLY**. Both query P3 decisions are
**NO_QUALIFIED_LOCATOR**. This admits descriptive catalogue metadata only, with
zero item, OCR, vocabulary, full-text, image, manifest or manuscript requests.
All exposure is DEVELOPMENT. No native, validation/test, DCS, CATMuS or global
dictionary body was opened; previous split/exposure limits remain unchanged.

## Verification and preservation

`results/E790/v1/independent_audit.json` reports
**PASS_SCOPED_FIELD_QUERY_RECORDS / PASS_SCOPED_PROVENANCE**, checking 136 frozen
bindings, three actual network starts, all retained bytes and their checksums,
conditional scheduling, raw schemas, stop decisions and owned-process chronology.
The parent ended normally in 2.858562 seconds; all owned children ended. All
completed storage guards ended zero without Disk154/NTFS140 or a stop reason.

Before source execution, qualification passed 12 token, 12 field, 25 query-schema,
30 HTTP, six stop, 24 body, nine invalid-URI and two path controls, plus seven
synthetic parent scheduling/stop cases. The unchanged E789 actual-process
success/failure/timeout controls and OP005 retention qualification are reused by
hash, not rerun or claimed as universal wire-framing proof. The pre-data HTML
stop interpretation and decimal-text validation note are frozen; neither changes
the raw sources or rescues a query. No prior partial audit is repaired by E790.
