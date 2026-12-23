_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E799 — One literal candidate scan and fixed front-matter identity test

17 October 2026, before implementation/acquisition. E798's fixed direct lookup
is CLOSED with P3NOT_READY_OR_UNKNOWN: first holding title includes both Tomus1
and Tomus2. This may be series-plus-volume wording or an actual identity problem;
unverified. New E799 tests the scan itself. It does not repair the old gate or
reopen searches. No catalogue PDF or original manuscript image is yet admitted.

Source selection: first E798 selected metadata response in original request
order with catalogue-title/Bandini/two-hint and at least one PDF-like record,
regardless of old other-volume failure. Then FIRST raw PDF-like file in its file
order, requiring scalar safe ASCII basename ending.pdf, ASCII decimal size within
12MiB,32hexMD5 and40hexSHA1. Preserve raw values/types/all alternative records.
No URL/suffix guessing, new holding or mirror. Current source fixes:
ID bub_gb_bDfhShEAeJIC, raw metadata response02, file index3,
filename bub_gb_bDfhShEAeJIC.pdf, size STRING9992965,
MD5 f1b93774d8e63606e489ecea3352aae4,
SHA1 166d7d034287c19e0f29172e5a82eca960e277ba.
Metadata reports437images versus image-archive filecount436; do not repair or
assume either equals PDF pages. Year1775/Latin/publicdomainmark are metadata
claims pending source inspection, not a verified edition or Voynich language.

Initial download construction HYPOTHESIS, not a literal returned object URL:
`https://archive.org/download/bub_gb_bDfhShEAeJIC/bub_gb_bDfhShEAeJIC.pdf`.
Exactly one initial GET, and at most ONE ordinary delivery redirect GET. Reuse
unchanged E784 redirect_target/entity_ready and separate reference by hash, with
new guard requirements: exact requested/resolvedURL, identity encoding, complete
EOF/no stream exception, declared length matching or absent. Redirect must be
301302307308, exactly one literal Location, HTTPS/port443-or-absent/no userinfo/
control/backslash/query/fragment, archive.org or anchored archive.org subdomain,
and exact `/download/ID/file` or `/(numeric/)?items/ID/file` path for same source.
No relative resolution, host rewrite, HTTP upgrade, alternateURL or second hop.
Ordinary matching delivery redirect is not a retry; retain both response bodies/
headers/Location/decisions. Explicit captcha/ClientChallenge/JavaScript-required
body or401403429 stops without follow. No cookies/auth/proxy/range/TLS changes.
No redirect from access challenge, no scripts or browser.

Max2GET; body cap12MiB except3xxbody cap64KiB. Retain all bytes/error fragments
separately/checksums. Final PDF P1 requires complete source size/MD5/SHA1 EXACT,
valid frozen PDF MIME/signature/trailer/transfer gate, plus new SHA256. Failure
stops parsing/rendering, no retry/resume/repair/replacement. These hashes tie
bytes to metadata, not independent historical authenticity or universal wire proof.
Run separate entity checker before any PDF parser; its owned process must end.

Only if P1 and independent byte audit pass: bundled pypdf strict parse and
Poppler pdfinfo, no text extraction/JavaScript/action execution. Require unencrypted
PDF, >=8pages and exact parser page-count agreement. Record counts separately
from metadata imagecount/filecount; disagreement with metadata remains UNKNOWN.
Inspect only first8page geometries at144dpi using unchanged E784 geometry rule:
positive finite boxes/unit1/rotation multiple90,<=20Mpixels perpage,aggregate RGB
working bytes<=96MiB. Parser errors/geometry mismatch stop, no repair or fallback.
Record all commands/runtime fingerprints/owned PIDs/stderr/terminal states.

Only if container/geometry ready: render PDF pages1-8 ONCE, full pages at144dpi,
PNG, using bundled Poppler. No crops/zoom/contrast/OCR/rerender/other page selection.
Wait renderer's SAME terminal process before audit. Separate independent render
and pre-view audit must pass byte/source/page-order/dimensions/PNG checks and
completed local guards BEFORE first image view. Do not repeat E784's early-audit
ordering error. Preserve partial output unviewed on failure, no rerender rescue.

Then view exactly those8full-page PNGs once in order and preserve per-page path/
hash/printedlabels/literals/confidence/observations/inferences/unknowns. Blank,
unreadable or unrelated pages remain data, no replacement. This is catalogue
DEVELOPMENT; incidental front-matter text logged, no claim to full volume reading.
No image export/modification, native or original-manuscript page is requested.

Question/prediction: does visible front matter explicitly identify the Latin
Laurentian catalogue, Bandini and TomusII? P2 FRONTMATTER_VOLUME2_IDENTITY_ONLY
only if visible evidence supports all three; wrong volume/title => NOT_READY,
unclear => UNKNOWN, preserve ambiguity. Date taken only if visibly read/confident;
metadata year not silently adopted. This does not establish shelfmark mapping,
the role of marker55, manuscript folio range, rule completeness/word encoder or
authorship. No later catalogue entries/page55 search/read in E799, even on P2pass.
Any targeted catalogue reading or OCR/text extraction needs a new registration.

Qualify producer AND separate checker before source: deterministic source/file
selection, exactURI/redirect/complete-byte/hash gates/stop controls, source-free
actual PDF parser/renderer geometry and process timeout/exclusive paths, frozen
first8schedule/observation schema. Reuse unchanged old controls by hash with
limits; freeze code/readers/runtime fingerprints and commit before GET. Final
checker imports no new producer, independently reconstructs sources/bytes/hashes/
observations are not external human/peer review. Preserve old partial audits.

LocalCPU; notify before run with maxima:12MiB finalPDF+64KiBredirect/<160MiB
newdisk/<768MiB RAM, socket45/networkchild180/acquisitionparent480/container60/
pdfinfo30/render120seconds, whole experiment<12minutes excluding bounded manual
reading/checkpoint. Checkpoint after entity/container/render/view stages; end/wait
owned children on timeout/storage stop. Disk154/NTFS140 stop/notify/no newstage.
All artifacts/TEMP/cache/project-local; existing bundled runtimes read-only,
no new environment/install. No GPU/Azure/reset/push/publication/contact.

Plain-language report/state/localcommit. Preserve raw/source checksums/editions/
witnesses/uncertainty/frozen failures/split logs/closed holdouts. No native/
protected/DCS/CATMuS/globaldictionary/newnativeimages, no manuscript transcription,
no full-catalogue OCR/text. FullencoderNOT_READY;no language/actualkey/meaning/
translation/decipherment. GoalACTIVE toward roughly20% allowance remaining,
finish or safely checkpoint active stages before stopping.
