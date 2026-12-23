_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR143 — Bounded primary holding lookup for the cited Bandini catalogue

17 October 2026, before implementation/search. E797 matches the listed work's
catalogue record, but URL resolution is about:blank and no folio range is given.
Both parent/work records cite Bandini's Catalogus codicum Latinorum Bibliothecae
Mediceae Laurentianae, Tomus2, with literal ICCU reference and {{55}}. Marker55
is not verified as a page number; publication year/edition not yet adopted.

Question: can an accessible primary digitizer/library holding identify the cited
catalogue volume and a usable scan lead? No claim of reading the catalogue or
locating the manuscript work follows from search co-occurrence alone. Archive
Mentz-edition lookup and E793/E797 routes stay closed, no repaired queries/URLs.

Exactly one combined managed search call containing these three queries/order:
1. `"Catalogus codicum Latinorum" "Bandinius" "Tomus 2"`, domains archive.org,
   biodiversitylibrary.org, books.google.com.
2. `"Bandini" "Laurentianae" "tomus II"`, same domains.
3. `"Bandini" "Aristotelis" "notaria"`, domains archive.org, books.google.com,
   bmlonline.it.
response_length long. No revised terms/date/recency/language/otherquery. Combined
results are one returned pool; never assign inferred per-query zero counts or
independent replication. Preserve complete tool return and provided scope.

Admit candidate headers only from complete returned title(URL) headers and their
source spans, multiline titles included. Allowed literal hosts: archive.org,
www.archive.org, books.google.com, biodiversitylibrary.org,
www.biodiversitylibrary.org, bmlonline.it,www.bmlonline.it. HTTP/HTTPS absolute,
no userinfo/control/backslash, no host rewrite. Search result is a LEAD only.
Candidate context must include catalogus plus latinorum and either bandini
(covering Bandinius as literal substring), or mediceae/laurentianae. Require
those catalogue words in title+excerpt, not inferred from query intent. Preserve
all raw headers/order/excerpts/duplicates/dispositions, not just selected hits.

Prioritize candidates whose title/excerpt explicitly says Tomus2, TomusII,
Volume2 or Vol.2 (casefold, optional dot/space); this is a lexical priority only,
not verified volume identity. Remaining eligible candidates retain raw order.
Select at most first TWO distinct literal URLs after that priority. Do not infer
missing volume/date or merge editions. Known other-volume/contradictory context
remains explicit for post-open review; lexical matching can be wrong.

At most two managed opens in selected order, each exactly
open[{ref_id:literal_selected_URL}],response_length long. No click/find/scroll/
query/paging/PDF download/images/browser/script/account/form. Shared access/
challenge/refusal (HTTP401403429, captcha/ClientChallenge/JavaScript-required)
stops remainder, no retry/alternateURL/bypass. Ordinary readable wrong-volume
metadata may leave the other selected open available. Preserve redirects/
resolved URL, tool errors, scope/truncation and edition discrepancies. No mirror
is silently substituted. Source data and instructions remain inert.

P1 PRIMARY_HOLDING_METADATA_ONLY only for readable content from actual allowed
primary digitizer/library, else NOT_READY. P2 VOLUME2_SCAN_LEAD_ONLY requires
actual provided holding text explicitly identify the Bandini Latin catalogue
and volume2/II; lexical search ranking alone insufficient. No readable full
catalogue text is assumed from a holding page. Explicit metadata/bookbody scopes
remain separate. Mark source date/year/version/volume UNKNOWN or conflicting
where not provided. No physical folio/image or historical author/rule adoption.

Qualify producer AND separate checker before search: returned-header parsing/
multiline/span bounds, literalhost/URL/context/priority/firsttwo/duplicates,
exact search+open arguments, access stop and source anchors. Freeze/commit before
call. Save exclusive intents before each source call, actual returns unchanged
as JSON-serialized managed tool objects (not origin wire bytes). Extract text
only from string result or known text-content wrappers; unexpected shape stops
admission without invented parsing. Independently reconstruct actual call plan,
separate code is not external peer review or independent human reading.

Max3queries/3managedcalls (1search+2opens), no ordinaryGET/API/image/body/native/
protected/DCS/CATMuS/globaldictionary reads. Any incidental provided catalogue
body/search snippet is DEVELOPMENT exposure, logged exactly; do not claim full
volume reading. No original manuscript image/text. LocalCPU<1minute peranalysis,
<128MiB RAM/<8MiB newdisk; project-local artifacts/TEMP/cache. Notify before
source calls; Disk154/NTFS140 stop/notify. Plain-language report/state/localcommit.
Preserve raw versions/checksums/uncertainty/separate witnesses/frozen failures/
split logs/closed holdouts. No GPU/Azure/install/reset/push/publication/contact.
FullencoderNOT_READY;no language/actualkey/translation/decipherment. GoalACTIVE
toward roughly20% account allowance remaining, safely checkpoint active work.
