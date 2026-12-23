_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E791 — Final fixed shelfmark-field metadata lookup

17 October 2026, before implementation or requests. E790 title queries returned
zero records. Its field source explicitly supplies row 12 name `Segnatura`, nick
`subjec`, row 2 title, and row 10 `Scheda di catalogo`/`relati`. E789 literal
secondary_alias `plutei` is retained. This is a new source-informed experiment;
E790 remains closed and negative. No new spelling or query mode is proposed.

Question: do either of the two already fixed modern locator strings return a
qualified metadata lead when searched in the observed shelfmark field? Mapping
from Rose's old `cod. Laurent. XXX 29` remains UNVERIFIED. No witness or rule
identity follows from numeric shelfmark agreement.

Source gate: first E789 frozen Plutei label lead must supply safe bare token
`plutei`; the frozen E790 field source must have exactly one literal name/nick
pair `Segnatura`/`subjec`, and exactly one nick `title` and `relati`. No fallback,
translation, slash stripping, case repair or config/visibility inference.

Exactly two fixed GETs, in order, unless shared access/HTML/transfer/deadline
stop. Logical terms: `Plut.30.29`, `Plut. 30.29`. Source instruction space-to-plus
then quote(safe='') on the whole `subjec^{term}^exact^and` searchstring. Prefix:
`https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=`.
Append `dmQuery/plutei/{search}/title!subjec!relati/subjec/20/1/1/0/0/0/0/0/json`.
13 parameters follow LR142; maxrecs20/start1/suppress1/docptr0/suggest0/facets0/
showunpub0/denormalize0/json. Return exactly three descriptive metadata fields,
provider documented maximum 100 bytes each. No assumption fields are untruncated.

Reuse frozen E790 HTTP/strict-JSON/pager/title/collection/pointer validation and
stop controls by hash. Additional `subjec` must be a nonempty scalar string in
every record; missing/incorrect type fails entire query schema without repair.
`relati`, if present, is retained verbatim but never followed. P3 locator lead
only when `subjec`.casefold equals exactly one fixed string and collection is
literally `plutei` or `/plutei`; title need not equal shelfmark. Preserve original
spelling, types, records/order/duplicates and cross-query copies, not independent
witnesses. Near matches are not promoted or queried. Unknown fields stay raw.

Predictions: P1 complete JSON or NOT_READY; P2 query schema or NOT_READY; P3 exact
modern-locator METADATA_LEAD_ONLY or NO_QUALIFIED_LOCATOR. Zero or failed results
do not establish catalogue/manuscript absence, endpoint exact/plus semantics or
mapping error. Public success scoped to these attempts/client/time only. Tenant
version UNKNOWN. This experiment will CLOSE this fixed-locator catalogue lookup
family if neither query yields a qualified lead: no further spelling, mode,
alias, field, broad query, browse or pagination rescue. A lead permits only a
separately registered metadata identity assessment, not item/image execution.

Max2GET/2MiB each/4MiB raw/<12MiB new disk/<256MiB RAM/local CPU/socket45/
child120/parent300sec. No redirect/retry/auth/cookie/proxy/range/TLS change,
unpublished item, item body/OCR/fulltext/vocabulary/image/manifest/browser/script.
Notify before run. Wait same shell session terminal before audit. Stop/notify on
Disk154/NTFS140 and end/wait owned child; parent guard alone may not end child.

Qualify source gates/URI and shelfmark-vs-title discriminator independently,
missing/duplicate/unsafe fields, raw types/bounds, frozen scheduling and stops.
Reuse prior unchanged component fixtures by hash. Freeze producer and separate
checker and commit before requests. Checker imports no new producer, rereads raw
separate implementation is not external peer review. Preserve failed checks.

All artifacts project-local. Catalogue DEVELOPMENT only; no native/protected/
DCS/CATMuS/global dictionary bodies or new native images. Preserve holdouts,
witnesses, source checksums, frozen results and exposure logs. Plain-language
report/state/local commit. No GPU/Azure/install/reset/push/publication/contact.
Full encoder NOT_READY; no language/key/translation/decipherment. Goal ACTIVE
toward roughly20% allowance remaining; finish or checkpoint owned work safely.
