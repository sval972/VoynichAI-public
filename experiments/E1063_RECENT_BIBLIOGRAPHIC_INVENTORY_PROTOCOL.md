_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1063 — One recent-publication metadata inventory

23October2026 UTC. Register/localcommit before implementation or request.

## Evidence question and bounded prior review

After E1061/E1062, more constructed agreement controls do not supply a physical
reference or meaning. This scope updates a bounded recent-publication bibliography
to identify a concrete primary-source question. It is not another remembered
historical-author/library query: E963's closed family and all source-copy/grid
stops remain unchanged. No title, authorship, method, peer review, independent
annotation, historical truth or decipherment is established by catalogue metadata.

Before registration: exact query and namespace required history and optional
OP012lookups each miss their bounded indices. Crossref provider/query conventions
were already used in E896/E928; the namespace miss is not first use, independence,
pristine evidence or exhaustive history. Review E928pointer/date-role limits,
E939/E940unavailable metadata, E963stop and E708priority. No old raw note/body/tail
search for absence or new leads. The date filter is a requested provider selection,
not an independently verified writing/publication chronology or complete literature.

## ONE fixed no-follow metadata GET

https://api.crossref.org/works?query.title=Voynich&filter=from-pub-date%3A2025-01-01%2Cuntil-pub-date%3A2026-10-23&rows=20&sort=published&order=desc&select=DOI%2Ctitle%2Cissued%2Ctype%2Cauthor%2CURL

No pagination, alternate order/date/query/namespace/provider/client/copy, redirect,
retry, DOI resolution, record/page/PDF/asset/image or article-body access. No email,
credential, account creation or external researcher contact. Ordinary verifiedTLS.
Accept application/json; Accept-Encoding identity. One logical opener, not a wire
or backend trace. Socket10s and total body20s, no automatic retry. Unsuitable
status/URL/headers=>zero explicit body reads. Complete body cap524288B plus ONE
prospectively allowed overflow-detection byte; oversize/partial/error body retained
but never parsed. Content-Length must agree with EOF if supplied. Duplicate MIME/
length/encoding, bad charset/encoding, excessive declared length or redirect refuse.

## Fixed complete metadata projection and forecast

Parse only a complete strict UTF8JSONentity. Duplicate keys, unpaired surrogates,
nonfinite values or malformed document refuse. Separate JSON validation/selector
implementations share standard-library JSON/runtime; no independent decoder claim.
Require status ok, message-type work-list and message.items of0..20objects.
Project ALL returned rows in provider order; unknown source fields stay private.
Whitelist original DOI,title,issued.date-parts,type,URL and author given/family/name/
ORCID/sequence. Preserve strings/arrays/spellings/order/missingness exactly; no
name concatenation, date correction, DOI case change, title normalization or merge.

Caps: titles0..4strings, each<=4096scalars; author list0..50objects, whitelisted
values<=512scalars; DOI<=512,type<=128,URL<=2048; date-parts<=4arrays of<=3integers,
each absolute value<=10^12, bool notint. These are bounded literal claims, not
certified calendar dates. Missing optional values None differ from explicit[];
wrong types/overcaps refuse the whole projection, not selectively skip a bad row.
No abstract, full-text, reference, affiliation or unexpected native example admitted.

Eligible literal bibliographic pointer iff complete title/DOI/type/URL fields exist,
some title contains Voynich with ASCII-letter boundaries ignoring ASCII letter
case only, type is journal-article/proceedings-article/posted-content, DOI matches
10.[4..9digits]/[1..480ASCII letters/digits or ._;()/:+-], and source URL equals
the literal https://doi.org/ plus that unchanged DOI. No URI prefix recovery or
case/host/path repair. Missing required fields=>row eligibilityNone; well-formed
nonmatching fields=>False. Primary forecastTrue iff at leastone eligible pointer;
zero=>False only if all rows assessable, otherwiseNone. No first/best paper is
automatically selected or opened. This does not certify relevance or independence.

Complete projected ASCIIJSON<=28672B; otherwise whole metadata projectionNone.
One complete authored human metadata view<=32768B with framing/status. No shortened
title/author list/row subset/prefix/tail/cap repair; exact raw source remains private.
All source material DEVELOPMENT/quarantined, native example membership unknown;
no feature/model/holdout use. Article content remains unread.

## Verification, closure and stop

Before actual: owned transport no-follow/header/status/zero-read/length/EOF/cap/
overflow/error/deadline cases; full whitelist/type/missingness/ordering/date/Unicode/
deadline/disagreement/ledger/input faults; exact complete-return receipt. Reuse
unchanged qualified E1057transport with new frozen specification; no old source
or E1053private result read. Freeze code/spec/context/runtime, localcommit, completed
launch guard/intent before the sole GET. Workers30s each, expected<one minute CPU
after request; all new artifacts<=128MiB including24MiB reserve. No install/GPU/Azure.

Raw retained under data/raw/external_methods/E1063with checksums/receipts; Git-ignore
does not promise clone availability. Keep raw versions/witnesses/uncertainty/frozen
protocol/results/split-exposure logs/28partials/LFS/map/closed scopes. Exact original
exec result retained before display, complete once-only receipt; truncated delivery
is a partial with no replay/normal receipt backfill. Plain-language report and
state/session milestone/localcommit. No push/publication/contact/provision/reset.
Any future named paper needs its own required source history/manual exposure review
and separately frozen identity/method question; no automatic followup or retry.
No language/key/sound/meaning/translation/decipherment established.
