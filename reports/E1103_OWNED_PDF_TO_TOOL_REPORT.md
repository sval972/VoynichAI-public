_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1103 — Complete owned PDF-to-tool delivery

## Plain-language explanation

**Question.** Can two PDF readers carry every character from a selected page
through the actual tool route without silently losing or changing text?

**Approach.** We created three invented PDFs: a readable three-page document,
a blank document and an encrypted copy. We also invented an invalid PDF-like
file. The expected third-page text was fixed before either reader extracted it.
Each reader ran in a fresh process. We compared the entire separate strings,
then tested the whole output at the registered size limit. Bounded opaque
transport fragments carried one complete tool return; they were not separate
source windows. We saved the complete original return before recording the
ending-clock receipt or displaying the whole window once.

**Finding.** The registered owned instrument contract passed. Both libraries
returned exactly the fixed readable page and exactly empty text for the blank
page. Encrypted and corrupt inputs refused before text extraction. Wrong
paths/contexts, missing/failed/deadline actors and malformed transport controls
refused at their specified gates. The three actual whole tool returns passed
two separately authored byte/value validators. A payload of exactly16,384ASCII
JSON bytes was delivered;16,385bytes refused whole with zero writer callbacks.

**Why this helps.** Earlier technical failures left a source-reading question
unanswered. This check establishes a more complete local measurement route
before any new authorized source study. It does not supply a decipherment clue.

**Limitations.** These are invented documents and strings. The two libraries
share a source, test specification, machine and bundled Python runtime. The
reviewers. Agreement is not evidence of historical spelling, glyph identity,
meaning or translation. The chosen software file fingerprints are finite;
they do not attest every transitive dependency, OS/configuration, V8 host or
backend. A successful invented PDF does not guarantee a different PDF will
extract correctly. No original failed E1092 payload was inspected or repaired;
its cause and original partial remain unchanged.

**Next step.** A separately registered source study needs its own history,
authorization where a closed scope requires an exception, input/version checks,
fresh runtime qualification and frozen release. E1103 itself always has a zero
external-source budget. Neither the pending cached-page3 permission question nor
the separate reviewer-availability question is answered by this result.
No language, cipher family, key, sound, meaning, translation or decipherment is
established.

## Technical record

The registered physical page is3of3. pypdf uses strict=True and pages[2].extract_text();
MuPDF refuses encrypted/repaired documents and uses get_text('text',sort=False).
Complete Unicode strings, ordering and line endings remain separate and exact.
The first two pages have different sentinels; neither appears in the selected
page. Whole-document parsing can read internals beyond the selected page.
This is not a claim that only physical page3bytes entered either library.

The page3 hand oracle has three lines, each with final LF, including café/naïve.
Canonical and blank pair payloads contain253and107ASCII JSON bytes. The separate
boundary fixture includes LF/CRLF, quotes, backslashes, a combining character,
a non-BMP scalar and a private-use scalar. These latter characters test transport,
not PDF glyph extraction. Whole payload cap16,384, whole display cap17,408,
private witness cap1MiB, prospective tool budget20,000tokens. No cap changed.

Actual flow order: CANONICAL_PAIR, BLANK_PAIR, PAYLOAD_EXACT_BOUND,
PAYLOAD_OVERFLOW_REFUSAL. Every emitted original typed return and fragment is
retained, with complete-byte receipts before interpretation. Fragments use at
most4,096hex characters per command line, avoiding an unbounded Windows argv.
Missing, duplicate, reordered, changed-total and changed-content controls refuse.
No actual emitted edition was rerun. Actual report truth also requires completed
process guards and actual-display command terminals, not persisted positive JSON.

Wrong-runtime and wrong-capsule controls ran in actual fresh processes. Dropped/
changed capsule byte identities were additionally tested at an instrumented
in-memory digest seam; these are not separate process or external attestations.
Deadline controls terminate/reap owned process trees and do not diagnose the
precise killed instruction. Reader imports are distinct from document callbacks.

The full qualification ledger is data/metadata/E1103_qualification_v1.json;
actual witnesses, terminals and original tool returns are under results/E1103/v1/.
New reader-specific capsules bind actual software origins. The controller retains
all54previous selected runtime records, plus newly selected loaded files.
The old E1056 environment/launcher and old full PDF capsule were not used.
The software wheel was verified and installed offline into a new project-local
vendor directory; that import probe alone was not called reader qualification.

## Preservation and exposure

Only newly invented document inputs were opened, rasterized or extracted.
All three canonical raster pages received a presentation review. That is not
historical glyph calibration. No retained source PDF, old private return,
native/protected corpus, validation/test text, retrieval, OCR, training, new
language/key fit or cloud resource was used. All artifacts/cache/TEMP/env stayed
inside the project; installed tooling was read-only. Raw checksums, witnesses,
uncertainty, frozen protocols/results, split/exposure logs, closed holdouts,
31original partials and six technical nonpasses remain preserved. Root LFS
tracking and the saved490-row local commit map remain unchanged. No push,
publication, contact, provisioning or usage reset was performed.

Selected reader file counts: {'pypdf': 194, 'mupdf': 110}. Full ledger checks: 32.
