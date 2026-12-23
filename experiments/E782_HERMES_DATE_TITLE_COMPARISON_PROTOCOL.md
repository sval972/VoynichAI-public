_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E782 — Prospective title/date catalogue comparison

17 October 2026, before E782 data. E781 returned exact echoed year query/zero
records. This new source-discovery experiment tests whether date metadata or a
specific journal-title query supplies leads. This is exploratory literature
acquisition, not a confirmatory native analysis or repair of E781/E780 results.

Run exactly TWO public catalogue GETs in order:
1. `title:hermes AND date:1874 AND mediatype:texts`
2. `title:hermes AND title:philologie AND mediatype:texts`
Same observed endpoint/ordered fields/JSON/rows50/page1/identifier ascending as
E781. No repeated E781 year query, pagination, fallback or additional query.
Preserve both responses, echoed parameters, all records and dispositions.
Prediction: date query finds records although E781's year query found none;
title query may expose differently represented publication dates. Neither
exhausts holdings or establishes archive absence. Zero/failed results retained.

After BOTH queries finish (unless shared access block stops scope), choose first
up to THREE distinct safe IDs across query1 then query2 returned order, whose
title is whole-word Hermes (E781 criteria), AND whose raw year/date explicitly
qualifies 1874: scalar/list-of-strings only; nonempty year must match four digits
exactly, date must begin four digits with a word boundary or hyphen/slash; at
least one recognized value, all recognized values 1874, any ambiguous supplied
value rejects. Missing field is UNKNOWN, not itself a conflict. Do not derive
year/volume from ID or query. Catalogues remain separate records; repeated IDs
share only the same literal item pointer, no merging of different witnesses.

One documented metadata GET per selected ID, max3; reuse E781's unchanged
qualified HTTP/strictJSON/catalogue/metadata/PDF-inventory gates and independent
reference implementation by exact file hashes. Item container criteria unchanged.
No file payload/download/preview/OCR/image/article/rule text in this scope.
Items that fail do not get replacements. If one catalogue gate fails without
shared access block, retain it and still run the second independent fixed query;
only admitted catalogue records contribute candidates. Shared401/403/429/HTML
stops all future calls, no bypass/retry/redirect/TLS change/auth/cookies.

Qualify new URL construction/two-query order/cross-query selection/year-conflict/
dedup controls on source-free fixtures, freeze producer+independent checker and
commit before requests. Audit all actual bytes/order/receipts/gates/exposure and
review or historical source certification. Preserve prior failed gates.

Bound:5GETs max,4MiB each/20MiB raw/<28MiB total/<512MiB RAM; socket45sec/child120sec/
supervisor8min. Notify before run; checkpoint each receipt; end owned child on
timeout. Stop/notify Disk154/NTFS140. LocalCPU only/no Azure/GPU/install/reset.
All files/TEMP/cache in project. No push/publication/contact/native/protected
body/globaldictionary/newnativeimage. Metadata is DEVELOPMENT, not pristine.
Report plain-language question/approach/findings/limitations/next; update state
and commit useful work. No language/key/meaning/translation/decipherment claim.
