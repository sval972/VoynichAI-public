_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E803 — One fixed primary digitizer catalogue query for Willis manuals

17 October2026. Before implementation/request. Metadata DEVELOPMENT only.
E802 was an unregistered museum-image proposal rejected on prior E768 history;
it made zero requests and is not a completed experiment. This is distinct E803.

## Plain-language question and evidence

We still lack a complete source-faithful shorthand encoder. LR148's managed
search yielded no formal catalogue candidate; incidental Folger snippets named
a copy. LR149's partial exhibition representation stopped before its item list.
Those scopes are closed, with no remainder or selector/query repair.

This experiment asks the primary digitizer's already documented catalogue
interface for explicit digitized Willis stenography-manual records. E798 used
the same public Archive query construction successfully for a different named
work. We reuse that interface knowledge, not its scientific target, data or
volume assumptions. No new web/API discovery, endpoint guessing or workaround
for a refused book route. The fixed new target is Willis's work as a possible
early-modern executable control. No native transmission or decipherment claim.

The exact new query URL is CONSTRUCTED, not a returned object pointer. It is
preserved in logs/source_history_lookups/E803_planned_query_v1.json. The OP006
lookup of that exact URL is unmatched within its bounded old index; manual
LR148/LR149/E798 review is authoritative. No first-use, pristine or independent
confirmation claim. The later catalogue may include different authors/editions;
do not merge John/Edmond/Robert Willis,1602/1617/1638 or physical/digital dates.

## Exact sole request

ONE ordinary GET to https://archive.org/advancedsearch.php with urllib.urlencode
pairs in this exact order:
q='title:stenographie AND creator:willis AND mediatype:texts';
fl[]=identifier,title,creator,date,year,mediatype; sort[]='identifier asc';
rows=50; page=1; output=json. Exact URL bound before source. No other query,
field/title spelling/year/sort/paging/endpoint/alias variation. No metadata-item
or file request, search engine, managed open, browser, HEAD, redirects, retries,
range/cookie/login/loan/challenge, certificate/proxy/provider changes.

status/ordered headers/complete entity or prefix/checksums/error fragments and
exception graphs retained separately. No strict wire-framing claim. Complete
HTTP200, identical requested/resolved URL, JSON MIME application/json or text/json,
identity/no content encoding, actual EOF, no exception/error and declared-length
agreement when present are required BEFORE strictUTF8 JSON parsing. Cap is not
EOF. On access denial/HTML/challenge/TLS/socket/cap/timeout/error, preserve and
stop without retry or parser fallback. Network permission must be authorized
before the first wrapper attempt; do not repeat E799's default-sandbox mistake.

P1 CHECKSUM_RETAINED_JSON_ENTITY_ONLY if transport gate passes; otherwise
NOT_READY. Strict JSON rejects duplicate keys, nonfinite values/overflow and
invalidUTF8. Catalogue schema requires object/no error or errcode/non-true success;
responseHeader.status integer0 (notbool); response object, numFound nonnegative
integer, start integer0, docs list <=50, numFound >=returned. Unknown/wrong shapes
NOT_READY. Preserve raw field types, every document and order, duplicate IDs,
reported totals and echoed parameters. First50 is not a whole-catalogue claim.

Record every document. An eligible lexical lead requires safe scalar ASCII ID
[A-Za-z0-9._-]{1,100}, excluding '.'/'..'; title scalar string or all-string list
with at least one case-insensitive 'stenograph' substring; creator scalar string
or all-string list with a source-explicit John Willis name ('John Willis' or
'Willis, John', case/whitespace-insensitive). Do not expand initials or infer
John from a different Willis, title or URL. Unknown/mixed types fail eligibility
but remain raw. Preserve distinct editions/date fields, not a1602-only filter.
Select FIRST TWO distinct eligible literal IDs in returned order, retaining all
duplicates and rejected rows; no title/ID inference or next page.

P2 CATALOGUE_SCHEMA_ONLY where schema passes, otherwise NOT_READY.
P3 LEXICAL_CATALOGUE_LEADS_ONLY if any eligible ID selected, otherwise NOT_READY;
never physical-copy identity, complete source, image availability or encoder.
Even a selected record cannot authorize a private/restricted file. No file list,
OCR/fulltext/PDF/image/rules/manuscript body requested here. Any later item/file
admission requires its own protocol/history lookup/access/readiness gates.

This fixed direct Willis catalogue lookup closes after the sole request,
including zero/ambiguous/failed results. No additional query variants or paging
to obtain a preferred result. A negative is not source or language absence.

## Scientific correctness and preservation

Before request, qualify separate producer/reference URL/HTTP/strictJSON/schema/
title/creator/types/ID/first-two/duplicate/order gates, including empty/service-
final drivers on synthetic positive and negative responses, including failed
request and skipped parser branches. Freeze code and results, commit first.
Checker imports no new producer; verify original raw bytes/hashes/URL/headers/
gates/order/owned PIDs/deadlines/clean terminal guards before metadata reading.

After a terminal independent audit, read the complete bounded derived catalogue
ledger once if <=100000 compact ASCII characters; otherwise explicitly leave
unread and stop, no selected excerpts. Freeze reader before source; preserve
chunk order/output limits and exact exposures. No source-informed eligibility
repair or claim from unread metadata. Plain-language report, source-role/exposure
log, concise state update and useful local commit.

Max1 GET/2MiB entity;45sec socket/120sec owned child/180sec parent; expected<3min/
<8MiB disk/<256MiB RAM/localCPU. Notify before run with stop/checkpoint plan.
Project-local artifacts/TEMP/cache only. Disk154/NTFS140 stop/notify/end-wait
recorded owned child/no dependent stage. No native/protected/DCS/CATMuS/global
dictionary/new native image, GPU/Azure/install/reset/push/publication/contact.
Preserve raw sources/checksums/uncertainty/separate witnesses/frozen failures and
split/exposure logs. Full encoder NOT_READY; no language, sound, actual key,
meaning, translation or decipherment. Goal ACTIVE to roughly20% remaining;
latest36%remaining/64%used, finish or safely checkpoint active stages.
