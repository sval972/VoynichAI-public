_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E765 — Exact signed PDF request returns a redirect

17 October 2026, America/Chicago. COMPLETE/CLOSED. Scoped correctness and
provenance P0 PASS; complete-PDF entity P1 and container P2 NOT_READY.

## Plain-language explanation

**Question.** Could the exact PDF address supplied by the Google Books catalogue
deliver a complete, independently checkable PDF?

**Approach.** Registered one request with no redirect or retry, qualified 13
source-free cases, and froze the acquisition and separate audit code before
requesting the address. Retained the response unchanged before deciding whether
PDF parsing was permitted.

**Finding.** The request returned HTTP 302 and a complete 519-byte response.
That fails the registered requirement for HTTP 200 PDF delivery. No redirect
was followed and no PDF parser, text extraction, rendering or reading occurred.

**Limitations.** This tests one exact source-provided address at one time. It
does not explain the redirect, establish signature expiry, prove book absence
or say whether another representation exists. The catalogue's edition and page
claims remain metadata, not independently verified physical-book identity.
Passing code and record checks is not external historical review.

**Next step.** Close this exact signed-address attempt without changing its
query or following the redirect. A distinct, previously retained literal
Internet Archive item pointer may receive a new bounded metadata-only source
inventory. Its physical copy must remain separate; no original rules or page
mapping can be adopted before actual source admission and a frozen reading plan.

## Evidence and independent checks

Registration commit `65e3f6374`; qualified code freeze commit `77b77aab6`.
The preregistration and LR124 target freeze retain the exact URL, its source
substring and hashes. Signature validity remains UNKNOWN. One ordinary GET,
64 MiB cap, 45-second socket timeout and 180-second supervising deadline;
no automatic retry, parameter edit, redirect, challenge, cookie or account action.

The unchanged qualified OP005 read1 adapter retained the entity and separate
error graph. The independently implemented byte audit passed record integrity
and rejected PDF readiness before any container parser. The frozen final audit
imports no producer helper, checks 22 frozen bindings plus actual bytes/hash,
status, EOF/error separation, exact URL, process lineage and stage order. Both
PDF gates remain NOT_READY. The exact entity SHA256 and ordered headers are in
`results/E765/v1/admission/entity_receipt.json`; raw bytes are preserved under
`data/raw/external_methods/E765/` with no interpretation of the rejected body.

All launched children ended. Registration, qualification, freeze, pipeline and
final-audit guards ended successfully with zero Disk154/NTFS140 events. The
source-free controls cover status, URL, MIME, error, incomplete EOF, cap,
exception, retry, appended error fragments and bad PDF signature. A header-only
control qualifies transport alone; container validity was never inferred from it.
No new numerical or imaging instrument and no scientific corpus test occurred.

## Exposure and preservation

One ordinary GET; zero managed/search/find, PDF/image views, text/OCR extractions,
native/DCS/CATMuS/holdout/global-dictionary body reads or new native images.
Documentary acquisition development only. All source bytes, uncertainty, separate
witnesses, tokenization, split/exposure ledgers, failed approaches and frozen
results remain intact. No new book content, historical word encoder, medieval
author attribution, native sign value, language, intended key or translation.

All new artifacts and temporary/cache locations are project-local. No unattended
contact. Structural or documentary fit is not decipherment.


## Additive artifact-seal correction

The original report and artifact manifest are preserved. The seal was run under
an E765-prefixed storage guard, so its own log was included while still empty.
The log gained the seal's final path-count output after hashing. Staging detected
this mismatch and refused to stage; no incorrect seal was silently rewritten.
The completed guard itself ended zero with no storage events. The additive v2
receipt verifies that this log is the only changed original binding, checks the
empty-file old hash, and binds its final bytes plus all other original artifacts.
This is a preservation/bookkeeping correction, not a rerun of acquisition or a
change to the HTTP302 result, failed PDF gates or 22-binding scientific audit.
The original manifest alone does not pass a fresh full-byte check; use it together
with results/E765/artifact_seal_post_close_addendum_v2.json. Independent historical
review and a global archive replay are still not claimed.
