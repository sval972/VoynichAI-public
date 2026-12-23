_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR124 — Literal PDF target retained; managed content unready

17 October2026 America/Chicago. COMPLETE/CLOSED. P0 provenance/caps PASS;
P1 edition metadata/P2 source-provided URL PASS; P3 managed PDF NOT_READY.

## Plain-language explanation

**Question.** Does the separate Google Books edition record expose a literal PDF
target without guessing a filename or retrying the OpenLibrary challenge?

**Approach.** Registered two managed actions: retrieve the exact admitted record,
check edition identity, then follow its first literal DownloadPDF link. Saved
the choice before clicking; no ordinary download or alternate link.

**Finding.** The record identifies Wattenbach1875secondedition/569printed pages.
Its first DownloadPDF link resolves an explicit Google Books PDF URL, but fetching
it in the managed reader gives Cache miss. The URL is now retained exactly;
PDF bytes, page count, image layout, completeness and historical rules are not.

**Limitations.** The reader labels metadata as crawled six months ago. Its new
retrieval record does not independently verify live HTTP freshness; the public
query signature may be stale, but its validity/cause of cache miss is UNKNOWN.
No signature/parameter regenerated. Catalogue metadata is not physical copy
identity or translation; Google/Oxford metadata stays separate from IA/OLcopy.

**Next step.** A separately registered FIRST ordinary entity admission of this
exact literal public URL could characterize delivery status/bytes, with no
redirect/retry/challenge/cookie/parameter changes. Admit a PDF container only
after independent byte checks; any rule reading needs another frozen scope.

## Source, verification and exposure

Registration `df01586c4`, before actions. Refreshed managed record has explicit
title/author/edition2/S.Hirzel1875 identity, Oxford original and569pages as source
claims. First DownloadPDF link is ID8/L24 in THIS representation; not inferred
from the older ID. Click returns a literal HTTPS books.google.com/books/download
target for idrEEJAAAAQAAJ/outputpdf, query/signature retained unchanged in
`results/LR124/v1/target_freeze.json`. No constructed endpoint or PDFbody received.

Independent audit imports no producer helper, verifies frozen source hashes,
all saved metadata/link/target anchors, exact URL/selection-before-request/order,
source role, cache-miss result and caps. Registration/target-freeze/final-audit
guards finish0 without Disk154/NTFS140. Managed-reader representation and metadata
dependencies remain shared limitations, not external historical peer review or
raw PDF checksum certification. No new numerical instrument or fixture replay.

Exactly2managed opens/clicks, including1failed PDF-resolution attempt;0ordinary
GETs/finds/searches/image/screenshot/OCR commands. No new PDFtext received; only
existing public metadata/TOC/popular-passage incidental OCR retained as development.
No native/DCS/CATMuS/holdout/globaldictionary body or new native image. No original
argument/example reading, rules/key/language/decipherment. All exact sources,
GPU/Azure/reset/contact/publication/push. Earlier failures/deviations unchanged.
