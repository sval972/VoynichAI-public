_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E794 — Parent volume compound-structure readiness

17 October 2026, before implementation/request. E792 parent metadata explicitly
lists Aristotelis Ars Notaria; E793's exact component query returned only the
parent and its lookup family is CLOSED. This is a different structure request
for the established parent pointer, not another query or component-ID repair.

Known sources: E791 first raw lead `/plutei`, integer pointer607275; E789 literal
secondary_alias plutei; E792 matching shelfmark/dmrecord and find607276.cpd.
Find is a filename, NOT an API pointer; preserve its numeric difference. Select
the first raw E791 qualified shelfmark lead with unchanged E792 selection logic.
Require E792 descriptive metadata schema/exact shelfmark and typed dmrecord
equality to that pointer, plus scalar find ending literally `.cpd`. No fallback.

Question: can one read-only structure request expose a complete bounded page
hierarchy, and does that metadata itself name the target work? No original page
or manuscript body is requested. Old-to-modern mapping and full rules unverified.

Documentation gap: LR142 retained function section lines296-319 names
dmGetCompoundObjectInfo and displays a flat-structure example, but omits a usable
HTTP signature/parameter list. Do NOT claim provider verification of this URI.
Register the alias/pointer/format construction as an operational hypothesis,
using the documented method name and general hosted HTTPS JSON service template:
`https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetCompoundObjectInfo/plutei/607275/json`.
Exactly one GET, no alternative signature/endpoint/retry/redirect/auth/cookies/
proxy/range/TLS change/scripts/browser. Failure closes this construction attempt;
it does not establish method/page/manuscript absence or justify guessing IDs.

Preserve entity/checksums/headers/URL/time/ownedPIDs/error graph. Reuse frozen
HTTP/strictUTF8JSON/stop and immutable retention/process controls by hash. Cap
4MiB raw/<12MiB newdisk/<256MiB RAM/localCPU/socket45/child120/parent180sec.
No body/OCR/fulltext/vocabulary/IIIF/manifest/image/native/protected/DCS/CATMuS/
global dictionary request. Server method behavior/tenant version remain unknown.

Response schema HYPOTHESIS: top-level object, no error/errcode/false success,
nonempty scalar `type`, and at least one page or node key at root. Walk dict/list
in source order, depth<=64/visitedJSONvalues<=100000, up to5000 page records.
Any object containing one of pagetitle/pagefile/pageptr must contain all three:
nonempty scalar title/file and safe nonnegative integer(notbool) or1..10ASCII
decimal string pageptr. Optional nodetitle must be a scalar string. Wrong/missing
reserved fields, no pages, wrong root, or bound exceeded => P2NOT_READY, no repair.
No claim these schema assumptions exhaust valid provider formats.

Derived index: each page's raw JSON pointer/title/file/pageptr with original
types/order; each nodetitle string and raw JSON pointer. Count exact typed repeated
pageptrs and exact repeated files/titles, preserving all copies. Do not normalize
leading zeros/case, merge witnesses, infer pageptr from filename, or execute any
path. Unknown fields stay in raw source, not followed or assumed permission.
Literal casefold ars notaria/ars notoria occurrences in page/nodetitles may be
reported as metadata-label leads only. Complete schema fit gives
P2 TREE_PAGE_SCHEMA_ONLY/P3 PAGE_STRUCTURE_METADATA_ONLY, not physical folios,
image admission, target range, text identity or productive shorthand rules.

After terminal independent audit, read the complete admitted page/nodetitle index
once if <=5000 records and <=400000 characters; otherwise preserve it unviewed and
report that limit. Freeze this reading bound now. No index-based crop/image/page
selection or downloads in this experiment; a later stage requires a new protocol.
No full-text extraction or lexical interpretation of original manuscript pages.

Qualify producer AND separate checker before source: root/reserved fields/order/
typed pointers/duplicates/limits/phrase counts, source gate/URI/scheduling/stop/
exclusive path controls; reuse unchanged components by hash. Separate checker
must not import new producer; reconstruct raw tree/gates/checksums/provenance/
implementation is not external human/peer review or historical certification.
Notify before run. Wait same shell session terminal before audit. Disk154/NTFS140
stop/notify/end-wait owned child, all artifacts/TEMP/cache project-local.

Plain-language report/state/local commit. Preserve raw witnesses/checksums,
uncertainty/frozen failures/split-exposure logs/closed holdouts. No GPU/Azure/
install/reset/push/publication/contact. Full encoder NOT_READY; no actual key,
language/meaning/translation/decipherment. GoalACTIVE toward roughly20% account
allowance remaining; finish or safely checkpoint owned stages before stopping.
