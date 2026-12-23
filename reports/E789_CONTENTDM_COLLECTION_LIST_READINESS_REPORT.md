# E789 — One collection-list request succeeds; Plutei is a catalogue lead

17October2026. CLOSED. Registration `ca34e08f6`; producer/separatecheckerfreeze
`d2bfc4a4f`, before the request. P0 scoped provenance PASS; complete JSON and
collection-list schema admitted; literal Plutei label lead only. No follow-up.

## Plain-language explanation

**Question.** Can the library-delegated host return a readable collection list
through the documented read-only interface? Provider syntax was known, but the
actual tenant's support, public access and response shape were unverified.

**Approach.** Registered one exact unauthenticated request and no redirects,
retries or follow-up. Tested the new HTTP/JSON/schema/label gates and actual
owned-process completion/timeout handling, froze both implementations, then
saved the returned bytes and source checksums. The independent checker reread
those bytes instead of trusting the producer's summary.

**Finding.** The request returned HTTP200/applicationJSON and a complete1,577byte
response containing13collection records. The tenth record is named Plutei,
with literal alias `/plutei` and secondary_alias `plutei`. This supplies a usable
collection lead. No collection field, item, text, image or second endpoint was
requested. The successful request ended in about1.02seconds.

**Limits.** This proves unauthenticated readability for this one request from
this client/time, not permanent public access or the tenant's software version.
The schema hypothesis fitted; it does not establish manuscript identity,
publication rights, a complete catalogue or the equivalence of Rose's old
locator and a modern shelfmark. The Plutei name is not a shorthand rule, language,
actual key or decipherment. The full historical encoder remains unready.

**Next step.** Separately register a bounded field-metadata request for the exact
Plutei lead, validating the literal candidate token before URL construction. The
source-provided secondary_alias offers a bare token without silently stripping
the slash from alias. Its operational role still needs testing. Do not infer a
manuscript ID, dereference the returned server path, obtain vocabulary or open
an item until the relevant next protocol is frozen.

## Actual request and raw source

Exactly oneGET:
`https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetCollectionList/json`.
This substituted the delegated host into LR142's documented full method template
and HTTPS/JSON choices; it was an explicit readiness hypothesis, not a literal
library object URL. Empty proxy handler/direct connection, no credentials/cookies,
redirects, retries, range, alternate endpoint, scripts/assets or TLS changes.

HTTP200, exactresolvedURL, identityencoding, EOFcomplete, declared/retained length
both1,577bytes, no exception or normalized incomplete read. Raw:
`data/raw/external_methods/E789/00_entity.bin`, SHA256
`6fbe6a61ddeb1f87d514d37317a7d32dde125ce4918c70561f640835aea8ca57`.
Its separate error graph is empty. Source timestamps/headers/ownedPIDs and parent
terminal receipt are in `results/E789/v1/run/`; parentelapsed1.021133seconds.

All13raw records/order/unknown fields are preserved without deduplication or
normalization. Every record has alias/name/path/secondary_alias. The derived
ledger indexes names/aliases and sourceJSONpointers; it does not replace the raw
records or silently discard their other fields. Record index9/pointer`/9` is the
only frozen label match. No alias or path was used for a second request. Publishing/
visibility roles remain uninterpreted; filesystem-looking source strings are
metadata, not instructions. No witness copies or source editions were merged.

P1 **COMPLETE_JSON_ENTITY_ONLY**; P2 **COLLECTION_LIST_SCHEMA_ONLY**;
P3 **PLUTEI_LABEL_LEAD_ONLY**; witnessidentityfalse/futurerequests0. The response
does not repair LR139's P0partial or earlier failed search/document scopes.

## Verification and preservation

Pre-request26body cases include invalid/schema/duplicate/nonfinite/overflow/BOM/
deepJSON/exactcap/oversize/rowcount and Unicode cases. Thirty HTTP/transfer and
thirteen label controls cover MIME/URL/encoding/completion/typed length states
and whole-word/substrings. Exclusive-path/nooverwrite/escaped-surrogate roundtrip
controls pass. Three actual local child cases verify success, failure and a
killed/waited timeout, with PIDs preserved. No network/source was used in design.

`results/E789/v1/independent_audit.json` reports
**PASS_SCOPED_SINGLE_ATTEMPT_RECORDS/P0 PASS_SCOPED_PROVENANCE**:
29bindings,one actual network start/exactentity hash,allownedchildrenended,
zerofollowups. It imports no producer and reconstructs HTTP/schema/label gates,
rawbyte count/checksum, source/parent/child chronology, guards and exposure.
The old36JSON/nineHTTP E781 fixtures replay offline. Unchanged OP005 retention
qualification is reused by hash with its13fixtures/9,380questions and explicit
wire-validation limits; those wire tests were not rerun. No universal strict
HTTP framing proof, external peer review or independent human reading is claimed.

The shell command and audit were terminal before dependent work. All completed
guards ended0 without Disk154/NTFS140 or stop reason. Actual exposure is public
collection catalogue metadata DEVELOPMENT, not manuscript text or a pristine
evaluation. Zero item/body/image/vocabulary/native/protected/DCS/CATMuS/global-
dictionary corpus reads/newnativeimages. NoGPU/Azure/install/reset/push/publication/
researchercontact. All artifacts/TEMP/cache stay project-local; raw versions,
checksums, uncertainty, separate witnesses, frozen failures and split logs remain.
