_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR141 — Official public collection-metadata documentation readiness

17 October2026, BEFORE implementation or searches. LR139's BML homepage names a
delegated CONTENTdm host; LR140 returned only a JavaScript shell. No collection,
object, modern shelfmark, complete encoder or manuscript language/key was admitted.
LR139's displayed-host qualification gap remains PARTIAL. Its code and unused
stages are preserved; LR140's corrected instrument does not repair that scope.

Question: does OCLC's official documentation supply an ordinary public, read-only
collection-metadata route and its literal syntax? The name `dmGetCollectionList`
is an explicit unverified method-name search hypothesis; no API is called from
memory. This stage reads provider documentation only, not the library's data.

One managed search call, response_length long, two queries in this order:
1. q=`"CONTENTdm" "dmGetCollectionList"`, domains=[help.oclc.org,oclc.org].
2. q=`"CONTENTdm" "API" "collection"`, domains=[help.oclc.org,oclc.org].
No rewrite, third query, alternate domain search, paging or endpoint probing.

All returned records and exact raw spans are kept before any open. Candidates
require nonempty scalar title/excerpt/URL, HTTP(S), no credentials and exact host
help.oclc.org, www.oclc.org or oclc.org only. Arbitrary CONTENTdm tenant subdomains
are not provider documentation. Casefold only; TITLE contains `contentdm` and
one of `api`,`web service`,`webservice`,`dmgetcollectionlist`. Combined title/
excerpt contains `api`,`web service` or`dmgetcollectionlist`. This is a lead
filter, not proof of public API availability or adequate documentation. Select
the FIRST TWO distinct eligible literal URLs in overall returned order; no
replacement after failure. Save/check the complete candidate ledger before opens.

Open each selected URL once, one per managed call, response_length long. Max
three managed calls total (one2-querysearch+2records). No click/find/followupdoc
link, ordinaryGET/download/API query, browser/JavaScript/assets, forms/account,
authentication, cookie action, TLS change or refused-route retry. Stop a failed/
challenged/auth-required document route; no substitute. Do not revisit the closed
library portals, Oxford, Archive edition queries, SLUB/JSTOR/Persee/oldBL/DMLBS.

Read the supplied technical documentation for source role, service/method name,
version/current-vs-legacy scope, literal endpoint/template, parameters and response
format, public/credential requirements, scope and failure semantics. Preserve
sample hosts/identifiers as SAMPLES/placeholders, not the actual library copy or
documented proof that the delegated tenant supports a service. No endpoint URL
construction or call to the library is authorized here. Do not use a write API.

P1 PRIMARY_DOCUMENTATION_ONLY requires actual provider documentation identifying
CONTENTdm and the API/web-service role; otherwise NOT_READY. P2 LITERAL_PUBLIC_
READ_METADATA_SYNTAX_ONLY requires an explicit collection-list/read operation,
endpoint/template and parameters/response format, with public/no-auth access
conditions supported by text; missing/ambiguous conditions remain UNKNOWN and
P2 NOT_READY. Authentication or write-only material does not authorize accounts,
keys, purchases or provisioning. Documentation/example success is not an actual
tenant metadata result, object/witness identity, full encoder or decipherment.

Managed returns may incidentally contain other technical/sample text. Preserve
the entire provided DEVELOPMENT exposure, not pristine. No historical rule/body
or corpus data adopted. Any later API experiment must be separately registered,
qualified/frozen/committed with bounded requests, raw byte/checksum retention and
an independent record checker. A zero/failed search is not service absence.

Before searches, qualify producer AND separate checker for exact-host lookalikes/
credentials/tenant rejection/title-vs-citation/missing fields/first-two/dedup/
call caps. Freeze both/commit before source. Final checker imports no producer,
reconstructs literal spans/selection/arguments/times/budgets/anchors/hashes/

Expected minutes; local CPU checks seconds; <2MiBnewdisk/<512MiBRAM. Notify
before execution. Project-local artifacts/cache/TEMP. Disk154/NTFS140 => stop/
notify/endownedchild. Preserve raw sources/checksums/uncertainty/versions/separate
witnesses/frozen failures/split-exposure logs. Plain-language report/state/local
commit. No native/protected/DCS/CATMuS/globaldictionary body/newnativepixels/
GPU/Azure/install/reset/push/publication/contact. Goal ACTIVE toward roughly20%
allowance remaining; safely finish/checkpoint active stages before stopping.
