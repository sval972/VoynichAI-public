_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E794 — Complete structure response fails the registered tree schema

17 October 2026. CLOSED. Registration `c45588faa`; code freeze `ee98cd722`,
before the single request. P0 scoped provenance PASS; P2 tree NOT_READY.

## Plain-language explanation

**Question.** Can a read-only structure request for the known parent volume
provide a usable page hierarchy without guessing page identifiers?

**Approach.** Registered one construction of a method named in provider
documentation, explicitly flagging its missing signature. Qualified and froze a
bounded tree parser, a separate checker and a post-audit reading gate. Retained
the exact response and transfer records without following any returned path.

**Finding.** The request returned HTTP200 and 15,377 bytes of complete JSON.
However, that response failed our frozen tree-schema or resource gate. The
original bytes are preserved, and the separate checker reaches the same result.
No complete page index was admitted. The reading gate recorded SCHEMA_NOT_READY
and produced zero chunks; no page-label reading or image request followed.

**Limitations.** This does not demonstrate an absent manuscript, an invalid
provider format or an unavailable page hierarchy. Our root/reserved-field/bound
assumptions were hypotheses. The conservative failure result deliberately does
not diagnose which schema condition failed. Complete JSON is not a complete
usable index, physical folio verification, historical identity or shorthand
rules. No language, actual key, translation or decipherment is established.

**Next step.** Register a local, explicitly post-response shape diagnostic on
these retained bytes, exposing only JSON paths, keys, types and lengths. Do not
change or rerun E794 into a passing result. Any new extraction schema must be
registered and independently qualified before its own execution; original pages
and images remain unopened.

## Actual source and gates

One exact GET:
`https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetCompoundObjectInfo/plutei/607275/json`.
The URI's alias/pointer/format role was an explicit operational hypothesis,
because LR142's retained section names the method and flat example but omits a
usable HTTP signature. This attempt establishes readability of this exact JSON
response at this client/time, not permanent access, tenant version or universal
parameter semantics. No retry, redirect, credentials, cookies, proxy, range or
TLS change occurred.

Parent selection used the first E791 raw qualified shelfmark record, E789's
literal secondary alias and E792's typed metadata gate. The requested integer
pointer607275 remains distinct from source filename607276.cpd. No slash stripping,
sibling arithmetic or component-query rescue. E793 stays closed.

Raw source `data/raw/external_methods/E794/00_entity.bin`, complete15,377bytes;
full SHA256, exact URL, headers, UTC times, owned parent/child PIDs and separate
empty error graph are preserved in receipts and the artifact seal. Original
fields/types/order/unknown values remain byte-for-byte intact. The raw entity
has not been manually printed or repaired after the failed schema.

P1 **COMPLETE_JSON_ENTITY_ONLY**; P2 **TREE_NOT_READY**; P3 **NOT_READY**;
reason **TREE_SCHEMA_OR_RESOURCE_BOUND**, complete_index false. This is a
negative readiness finding for this protocol, not a provider-validity judgment.
The registered post-audit reader preserved its unready plan under
`results/E794/v1/index_reading/plan.json`; ready false, zero reading chunks.
No root label, page label, file, page pointer or target range was admitted.

## Verification and preservation

`results/E794/v1/independent_audit.json` reports
**PASS_SCOPED_STRUCTURE_RECORDS / PASS_SCOPED_PROVENANCE**:87 frozen bindings,
one network start,15,377entitybytes, independent raw source/URI/tree/schema/byte/
hash/chronology/owned-process/guard reconstruction. It imports no new producer.
All owned children ended normally. All completed guards ended zero without
Disk154/NTFS140 or stop reason. Exact runtime is retained in the parent summary.

Before source, nine source-gate, six URI, 30 tree, 30 HTTP, ten body and six
synthetic scheduling/stop cases passed, plus two path and four reading-payload
controls. Tree cases cover root shape, nested source order, escaped JSON pointers,
integer/string/leading-zero pointer distinctions, duplicates, reserved fields,
depth/value/page/index bounds and literal phrase spacing. The pre-data 512KiB
compact-index resource stop prevents long shared paths from expanding a small
response into excessive output. It does not declare the provider format invalid.
Old actual-process and retention controls are reused by hash, without universal
peer review or an independent human reading.

All exposure is structure-metadata DEVELOPMENT. Zero manuscript body/OCR/fulltext/
vocabulary/image/IIIF/manifest/browser/script/native/protected/DCS/CATMuS/global
dictionary requests. No index chunks were viewed. Historical witnesses, source
versions, uncertainties, prior partial audits and split/exposure logs persist.
