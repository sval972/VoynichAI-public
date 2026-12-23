_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E797 — Work metadata matches; URL-item resolution returns about:blank

17 October 2026. CLOSED. Registration `ce4c2a26d`; code freeze `d9cb0a550`,
before both requests. P0 scoped provenance PASS. No destination was fetched.

## Plain-language explanation

**Question.** Does the literal work entry found in the parent structure have a
matching descriptive record, and does its URL item supply a usable destination?

**Approach.** Registered one descriptive request and a second request permitted
only after title, filename and typed record-number matching. Reconstructed the
structure source, qualified and froze both implementations and the reader, then
retained each response. Read only the registered metadata fields after the
independent audit completed.

**Finding.** The descriptive record matches the source title, filename and record
number. Its identifier is exactly `IT:FI0100_Plutei_30.29_0016`, with `conten`
equal to `Plut.30.29`. The URL-item response is literally `about:blank`. It passes
the URL-string schema but fails the absolute HTTP/HTTPS destination-lead gate.
No destination or original manuscript page was opened.

**Limitations.** This strengthens the catalogue-level association of the component
with the volume. It does not verify Rose's old shelfmark mapping, physical text,
authorship, rule completeness or a target folio range. Empty descriptive objects
are preserved, not evidence of absent text. The blank URL does not establish
that the manuscript images or the work are unavailable. No language, actual key,
translation or decipherment is established.

**Next step.** Preserve this stopped URL route. Register a bounded primary-source
lookup for the Bandini catalogue explicitly cited by the record, to seek an
independent catalogue description or folio locator. Its literal `{{55}}` suffix
is not yet a verified page number. Do not repair about:blank, substitute another
record, infer an image URL or reopen the closed E793 identifier query.

## Actual requests and metadata

Two GETs only, in order:

1. `https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/plutei/607272/json`.
2. `https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetItemUrl/plutei/607273.url/json`.

Both were HTTP200/application-json, complete transfers, total1,600entitybytes.
Original bytes and separate error graphs are under
`data/raw/external_methods/E797/`; full SHA256 values, headers, exact URLs,
UTC times and owned PIDs are in `results/E797/v1/run/` and the artifact seal.
No redirect, retry, credentials, cookies, proxy, range or TLS change occurred.

The source was rebuilt from E794's unchanged raw entity under E796's declared
schema, with exact equality to its preserved index. E796's seven complete
reading receipts and audit passed the prerequisite. Source entry205 is the
first exact full-label match. Pageptr string607272 and filename607273.url remain
different literal values, without sibling arithmetic or slash stripping.

All first-response gates pass: title `XVII. Aristotelis Ars Notaria`, find
`607273.url`, dmrecord string`607272` numerically equal to the source pointer.
Optional identi equals E792's work token. Subjec, descri, source and contri are
empty objects; conten is scalar `Plut.30.29`. Creator metadata reports
`Aristotelis;Aristoteles`, not independently established authorship. Datazi is
1201-1300, while date enumerates that range; these are not100dated observations.
Rights reports CC BY-NC-SA, not an adopted global permission conclusion.

The catalogue reference names Bandini's *Catalogus codicum Latinorum Bibliothecae
Mediceae Laurentianae*, Tomus2, with literal `{IT\ICCU\RAVE\006303} {{55}}`.
It supplies no folio range in the fixed fields read. The marker's role remains
unverified. Unknown raw fields, empty structures, types and spellings are intact.

First response: P1 **COMPLETE_JSON_ENTITY_ONLY**;
P2 **WORK_DESCRIPTIVE_METADATA_SCHEMA_ONLY**; P3 **MATCHING_WORK_METADATA_ONLY**.
Second response: P1 **COMPLETE_JSON_ENTITY_ONLY**;
P2 **URL_ITEM_SCHEMA_ONLY**; P3 **NOT_READY**. The retained URL parses as scheme
about, no hostname, path blank. It is neither upgraded nor followed. Parser
interpretation uses the shared standard library with separately implemented gates,
not full RFC/DNS validation or request readiness. Public success is scoped to
these two attempts; tenant version/general access remain unknown.

## Verification and exposure

`results/E797/v1/independent_audit.json` reports
**PASS_SCOPED_LITERAL_WORK_METADATA_URL_RECORDS / PASS_SCOPED_PROVENANCE**:
119 frozen bindings,2networkstarts,1,600entitybytes, full source reconstruction,
literal selection/URI/typed matching/conditional order/raw hashes/owned process/
chronology/guard checks. All owned children ended; all completed guards ended
zero without Disk154/NTFS140 or a stop reason. Exact runtime is in the summary.

Before source,12selection,12URI,15metadata,22URL,20body,5payload and7synthetic
driver cases passed, plus actual reader preparation and exclusive-directory
checks. Unchanged HTTP/retention/process controls are reused by hash with their
limits, not universal wire certification. The checker imports no new producer;

The fixed metadata/URL payload was read once after terminal audit:1chunk,
1,299compact-ASCIIcharacters, with exact range/hash/reading receipt/clean guard.
The URL was readable metadata even though its P3 destination gate failed.
Zero destinations/images/original text/body/OCR/vocabulary/IIIF/manifest/browser/
script/native/protected/DCS/CATMuS/global dictionary requests. Exposure is
catalogue DEVELOPMENT only. Distinct witnesses, frozen failures, checksums and
split/exposure qualifications remain; holdouts stay closed.
