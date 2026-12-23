_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E790 — Collection-field readiness and two fixed shelfmark-metadata queries

17October2026, BEFORE implementation/requests. E789 oneunauthGET succeeded:
13collectionrecords; index9 name`Plutei`, alias`/plutei`, secondary_alias`plutei`.
That is a collection lead, not Rose's Florentine witness. All raw fields/order
and source SHA6fbe6a61… are preserved. LR142 supplies classic-version read-only
field/query syntax, HTTPS constraint and explicit showunpub=0 option; tenant
version and general access permissions remain UNKNOWN. No item/body/image read.

Question: does the bare source token function as an API alias, and can the
reported fields support fixed title queries for the candidate modern locator?
Rose's `cod.Laurent.XXX29`→`Plut.30.29` mapping remains an explicit hypothesis.
No historical heading/date/completeness/author/language/key is established.

Select FIRST E789 frozen label-lead row in original order; bind actual raw source,
not a regenerated list. Its `secondary_alias` must be a nonempty scalar string
matching ASCII[A-Za-z0-9_-]{1,100}. Use that literal string only. No slash removal,
Unicode repair, from-path inference or fallback to alias/name. Bare-token role
is an operational hypothesis. Preserve original alias/name/path/secondary_alias;
never dereference server paths. Current source fixes expected token`plutei`.

Exactly one initialGET on the same HTTPS host using provider full template:
https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetCollectionFieldInfo/plutei/json
No redirect/retry/auth/cookies/range/proxy/TLSchange/alternateendpoint. Preserve
rawentity/checksums/headers/status/URL/time/ownedPID/errorfragments separately.

Field response schema is a HYPOTHESIS: strictJSON top-level list, <=500objects,
each nonempty scalar strings `name`,`nick`; unknown fields/config values kept
verbatim in raw source, all records/order/duplicates retained. Exactly ONE row
must have nick LITERALLY`title`; no casefold/renaming/synonym/otherfieldfallback.
Candidate field nickname must satisfy the same ASCII safe-token regex. Config
search/hide/type/visibility flags remain uninterpreted; do not infer permission.
No title/missing/duplicate/unsafe/failed field schema => stop with queriesNOT_RUN.

Only if this field gate passes, issue BOTH fixed independent dmQueryGETs in
order, unless sharedaccess/challenge/transferfailure stops future calls:
1. logical title `Plut.30.29`.
2. logical title `Plut. 30.29`.
No third variant/rewrite/paging/otherfield/date/figure/content selection. These
are locator hypotheses fixed BEFORE field data, not translations. Query request
parameters in provider-signature order:
`dmQuery/plutei/{searchstrings}/title/title/20/1/1/0/0/0/0/0/json`.
searchstrings=`title^{term}^exact^and`. Per source instruction, a literal ASCII
space in the SECOND fixed term becomes `+` inside that logical searchstring;
percent-encode the whole searchstrings component with quote(safe=''), including
carets and plus. Keep original logical title and exact encoded URL/derivation.
All path separators remain framing; the alias/field tokens are validated literals.
maxrecs20/start1/suppress1/docptr0/suggest0/facets0/showunpub0/denormalize0/JSON.
Start/exact/plus behavior are endpoint hypotheses; no returned-zero rescue.

Query response schema is another HYPOTHESIS: top-level object/pager object and
records list<=20. pager start/maxrecs/total are nonnegative integers(notbool) or
ASCIIdecimal strings; maxrecs1..20 and total>=numberreturned. Preserve original
types, pagination claims and all unknown fields; no coercion of source versions.
Records each object with nonempty scalar`title`,`collection` and nonnegative
integer(notbool) or1..10ASCIIdecimalstring`pointer`. Sourcecollection must literally
equal observed`plutei`or`/plutei` for a target lead; keep the spelling, no merge.
Service error/wrongtypes/shapes => NOT_READY with rawsource preserved, no parser
repair. An ordinary JSON-level failure in query1 may leave query2 available;
HTTP401/403/429/HTMLchallenge/transferfail/deadline stops remainder, no replacement.

Modern-locator lead only if returned title casefold equals EXACTLY one of the
two registered logical titles and collection/pointer fields qualify. Preserve
every hit/disposition/order and duplicate copies across queries; these are not
independent manuscript witnesses. No item request, body/OCR/fulltext/vocabulary/
collectionwords/unpublishedrecord/IIIF/manifest/image/PDF/script/browser. Do not
infer witness identity from numeric title, or article/rules presence/completeness.

Max3GETs/2MiBeach/6MiBraw/<16MiBnewdisk/<256MiBRAM/localCPU, socket45/child120/
totalparent480sec/checkpoint eachrequest. Notifybeforerun; waitactualshellsession
terminalbeforeaudit. End/waitownedchildontimeout/storage stop. Disk154/NTFS140
stop/notify/nofurtherexperiment. All artifacts/TEMP/cache projectlocal. Empty
results are not catalogue or source absence. No unregistered followup.

Qualify producer AND separate checker before source for source-row/token
selection, exactURI/percentencoding/parameterorder, HTTP/MIME/strictUTF8JSON/deep/
duplicate/nonfinite/bounds, field uniqueness/type, pager/record types, literal
locator/collection labels, frozen conditional query scheduling and stop/path
controls. Reuse unchanged E789 process/retention/JSON components byhash where
appropriate; do not mutate old code/results. Freezeboth/commitBEFOREGET. Checker
importsno producer, reconstructs actual requests/rawbytes/gates/order/derivation/

P1boundedJSON/readiness; P2field/schema only; P3modernlocator METADATA_LEAD_ONLY
orNOT_READY. Publicsuccess scopedtoactualattempt/client/time;tenantversionUNKNOWN.
Plain-language report/state/localcommit. Preserve rawchecksums/uncertainty/
separateR/O/a/Florentinewitnesses/frozenprotocols/failures/split-exposurelogs.
CatalogueDEVELOPMENT only; no native/protected/DCS/CATMuS/globaldictionary bodies/
newnativeimages/GPU/Azure/install/reset/push/publication/contact. Fullencoder
NOT_READY;no language/sounds/meaning/actualkey/translation/decipherment. GoalACTIVE
towardroughly20%allowance, safelyfinish/checkpointstages.
