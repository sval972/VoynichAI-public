_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E793 — Exact component-identifier query and conditional descriptive metadata

17 October 2026, before implementation/requests. E792 catalogue source contains
18 pipe-separated entries. Raw entry index15 is `XVII. Aristotelis Ars Notaria;
Aristoteles; {IT:FI0100_Plutei_30.29_0016}`. Preserve its displayed numeral,
position, attribution and braces. No original manuscript page has been read.

Question: does this source token identify a component catalogue record, and can
its descriptive metadata locate the reported work within the modern volume?
Old-to-modern shelfmark mapping, author, text identity and complete rules remain
unverified; this is catalogue route readiness, not a translation experiment.

Source gate: reconstruct E789 first Plutei secondary_alias token `plutei` and
E790 field-list schema. Exactly one name/nick pair `Identificativo`/`identi` and
exactly one nick each title/subjec/conten/relati. No config/permission inference.
Select FIRST E792 raw source pipe entry with exact displayed title
`Aristotelis Ars Notaria` after an ASCII Roman-numeral-dot-space prefix, exact
author `Aristoteles` and braced identifier of form
`IT:FI0100_Plutei_30.29_` plus four ASCII digits. Source fixes index15/0016.
Declared interpretation: semicolon-space separates these three fields and one
pair of outer braces encloses an identifier. Remove only those delimiters for
query construction; preserve raw entry, numerator, author, braces and ID. This
grammar and the identifier-field/API role are operational hypotheses, not
literal object URL evidence. No general title, ID, spelling or author search.

One exact initial GET, prefix
`https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=`:
`dmQuery/plutei/{search}/title!identi!subjec!conten!relati/title/20/1/1/0/0/0/0/0/json`.
search is quote(safe='') of literal
`identi^IT:FI0100_Plutei_30.29_0016^exact^and` (colon percent-encoded, no space).
Provider signature/settings as LR142/E791, maxrecs20/start1/suppress1/docptr0/
suggest0/facets0/showunpub0/denormalize0/JSON. Return five descriptive fields.
No field-byte truncation is assumed; E791's documented-limit mismatch persists.

Reuse frozen E790 HTTP/strict-JSON/pager/title/collection/pointer query schema by
hash. All records must additionally have nonempty scalar identi. Preserve
subjec/conten/relati values or absence/types verbatim, not normalized. Qualified
component lead requires identi equal the extracted token EXACTLY and collection
literally plutei or /plutei. Title casefold equality to source title is a separate
observation, not a fallback. Select FIRST qualifying record in raw order; all
copies remain separate, no duplicate/witness merging. No lead => stop and close
this component-ID lookup without spelling/title/field/query/mode/browse rescue.

ONLY if complete transfer/strict JSON/query schema/exact-ID lead all pass, one
conditional GET `dmGetItemInfo/plutei/{pointer}/json`, using its source-typed
pointer's literal decimal representation (same safe-pointer rules as E792).
Never use find/cpd/sibling arithmetic or catalogue work suffix as API pointer.
No other followup. HTTP401/403/429/any HTML MIME/prefix, transferfailure or deadline
stops future calls. No redirect/retry/auth/cookies/proxy/range/TLS change.

Metadata P2: top-level object, no error/errcode/false success, nonempty scalar
title/identi. P3 EXACT_COMPONENT_METADATA_ONLY if identi exactly equals selected
source identifier, otherwise NOT_READY. Preserve subjec/conten and dmrecord raw
types; optional dmrecord decimal equality to requested pointer separately
observed, not assumed. Index fields title/identi/subjec/conten/descri/source/
relati/creato/contri/date/datazi/rights/dmrecord/find: presence/type/string lengths
and UTF8 representability per E792's pre-data note; no value repair. Literal
phrase counts are catalogue wording only. After terminal independent audit,
read these fixed descriptive fields once and log exact exposure. Catalogue
folio/page references remain claims needing image verification; no automatic
parse into original page numbers, dates, authorship or productive word rules.

Max2GET/2MiB each/4MiB raw/<12MiB newdisk/<256MiB RAM/localCPU/socket45/
child120/parent300sec. Notify before run; wait same shell session terminal before
audit. Disk154/NTFS140 stop/notify/end-wait owned child. Project-local artifacts,
TEMP/cache. No item body/OCR/fulltext/vocabulary/IIIF/manifest/image/browser/
scripts/native/protected/DCS/CATMuS/global dictionary bodies. Server metadata
method's documented internal OCR-presence/size checks are not client body reads.

Qualify producer AND separate checker on literal entry grammar/source uniqueness,
URI, ID-vs-title discriminator, schema/types/bytes, first-lead selection, conditional
scheduling/stops/path controls. Reuse unchanged process/HTTP/JSON/retention by
hash. Freeze/commit before requests. Checker imports no new producer, reconstructs
actual raw sources/URLs/gates/order/checksums/ownedPIDs/guards. Finite fixtures and

Plain-language report/state/local commit. Preserve all raw versions/checksums,
separate witnesses, failed approaches, uncertainty and split/exposure logs. Any
later page/image stage needs separate preregistration. No GPU/Azure/install/
reset/push/publication/contact. Full encoder NOT_READY; no actual key/language/
meaning/translation or decipherment. GoalACTIVE toward roughly20% remaining,
with active work finished or safely checkpointed before stopping.
