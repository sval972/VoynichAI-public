_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E795 — Empty-object node label supplies a sufficient frozen-schema rejection

17 October 2026. CLOSED. Registration `040e4aba8`; code freeze `cee9929ee`,
before diagnostic execution. Post-response exploratory diagnosis, no new GET.

## Plain-language explanation

**Question.** Why did E794's complete JSON response fail our frozen hierarchy
parser, without reading manuscript pages or the returned page-label values?

**Approach.** Registered a small schema preview showing keys, types and lengths,
with no scalar values. Qualified two implementations on synthetic structures,
committed their freeze, then diagnosed the retained response. Read the complete
bounded diagnostic only after the independent audit finished.

**Finding.** The root has the expected shape, but `/node/nodetitle` is an empty
object. E794 required every optional nodetitle to be a string, so this provides
a sufficient reason for rejection. Two deeper page arrays have lengths190 and18.
Their values were below the preview depth and were not exposed.

**Limitations.** This identifies a sufficient mismatch, not every possible deeper
schema issue. The array lengths are metadata positions, not verified physical
folios, pages containing shorthand or independent witnesses. No title, filename,
page pointer or original manuscript text was read. E794's failed result stays
unchanged. No language, actual key, translation or decipherment is established.

**Next step.** Separately register a local extractor that explicitly accepts
and retains an empty object in the nodetitle field, without converting it to an
empty string or treating it as meaningful text. Keep other schema/resource gates
frozen, qualify the new producer and checker, then test and log its index reading.
No image request follows automatically.

## Source, bounded coverage and diagnosis

The sole input is E794's original15,377-byte entity, SHA256
`8f46dd75e2103ab88291d040e696cb3c70b44233121adc44c604326dd2e98671`.
It remains at `data/raw/external_methods/E794/00_entity.bin`; no replacement,
re-serialization of the source, retry, download or old-parser rerun occurred.
The diagnostic is `results/E795/v1/diagnostic.json`.

All root gate observations pass: object, no error/errcode key, no non-true success
flag, nonempty string type field and a root node/page key. The root contains
`type` and `node`; `/node` contains nodetitle (empty object) and node (list of2).
Its two list elements contain scalar string nodetitles of51 and9characters and
page arrays of190 and18elements, respectively. These describe types and lengths;
the type string, labels, filenames, numeric pointers and scalar values are absent.

The preview contains11rows/2,572compact-ASCIIcharacters and completes its fixed
depth4/first32dictchildren/first2listelements traversal. It explicitly stops before
190+18page-array elements. This is a complete *bounded preview*, not the full
hierarchy. No conclusion about leaf field validity, duplicate page identities,
target work range, physical pagination, image accessibility or text completeness
follows from this diagnostic.

E794's optional-node-label test rejects any non-string nodetitle. The observed
empty object therefore suffices to reject this response at `/node`, independently
of the unviewed leaf structures. The result is a parser-schema mismatch, not a
provider-format invalidity or manuscript-absence finding. Empty objects remain
typed empty objects, not supplied empty text or discarded uncertainty.

## Verification, exposure and preservation

`results/E795/v1/independent_audit.json` reports
**PASS_SCOPED_POST_RESPONSE_SHAPE_DIAGNOSTIC / PASS_SCOPED_PROVENANCE**:22 frozen
bindings, retained input checksum, fixture replay, independent preview equality,
the unchanged prior failure/readiness gate, chronology and clean storage guards.
The checker imports no new producer. Eighteen source-free cases qualify root
conditions, types, Unicode/lone surrogates, depth/order/escaped paths, child/key/
path/preview bounds and scalar-value nonleakage. No universal historical or
scientific correctness claim follows from agreement on these fixtures.

All guarded stages ended zero with no Disk154/NTFS140 or stop event. Actual
diagnosis used local CPU and zero network requests. The bounded diagnostic was
reading are not external peer review or an independent human observation.
Original raw checksums, frozen failures, witnesses and split/exposure logs persist.

New exposure is keys/types/lengths from catalogue structure metadata DEVELOPMENT,
not page-label values or original text. Zero images/body/OCR/vocabulary/IIIF/
manifest/browser/scripts/native/protected/DCS/CATMuS/global dictionary reads;
holdouts remain closed. No change to E794's parser, result, index plan or seal.
