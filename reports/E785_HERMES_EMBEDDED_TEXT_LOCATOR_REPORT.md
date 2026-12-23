_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E785 — One literal article-heading candidate at PDF page 317

## Plain-language explanation

We used the scan's existing text layer to find where Rose's article might begin.
The computer extracted text once from every one of the journal's 516 PDF pages.
The fixed search found one standalone “ARS NOTARIA” heading, at PDF page 317.
This gives a concrete place for the next visual reading.

The text around that heading contains obvious recognition errors. We have not
corrected them or treated them as a reliable transcription. The result does not
yet prove that PDF page 317 is printed page 303, that the entire article is
present, or that its shorthand rules form a complete encoder. The next step is
a registered, fixed visual window beginning at the candidate, with the printed
page numbers and article boundaries checked directly.

This experiment deliberately machine-read the embedded layer of the whole
known-script journal, including unrelated articles. It was not a target-only
or pristine evaluation. No new manuscript images or protected corpus text were
opened. This is historical source preparation, not a Voynich decipherment.

## Registered method and observations

Registration `efda999ed`; producer and separately implemented checker frozen
and committed before source extraction in `26aca3db0`. Source:
`data/raw/external_methods/E784/01_entity.bin`, SHA256
`9166af5a0f9f6ea7426ebe2e48c4e0407d1869ff2a37bb287c403c5e2c128758`.
The source remained unchanged. E784's printed title says eighth volume/1874;
catalogue date1886, metadata520images versus516PDFpages and degraded-PDF warning
remain preserved. E784's early-audit ordering exception remains separate.

Pypdf6.10.0 strict, using unchanged E777 `extract_selected`, extracted each page
in ascending order. Every page has an intent, receipt and raw derived UTF8 bytes.
There were 516 attempts and 516 completed receipts, eight empty text outputs,
and 1,293,046 retained text bytes. Empty text does not establish a blank image.
The run ended normally within about144seconds; no retry, fallback or new OCR.

Frozen locator: ASCII case-insensitive standalone `ARS` plus horizontal space
and `NOTARIA`, optional final period, within the first12 nonblank lines. No
joining, confusable folding, substring rescue or OCR spelling repair. One match:

- PDF page317; physical line index0; nonblank rank1.
- Exact raw literal `"ARS  NOTARIA. "`, character interval[0,14).
- Retained page output `results/E785/v1/run/text/page-317.utf8.bin`.
- Nearby raw OCR includes `Tirooitcbe` and `Steno^phie`; these errors were retained.

The first-three rule therefore selected only provisional page317. We do not
derive printed303 by subtracting a supposed global offset. No other page was
chosen by a relaxed heading or cleaner text.

**P1 nonempty derived text present; P2 provisional heading locator found.**
These outcomes concern this exact literal rule on the retained embedded layer.
They do not establish the absence of differently rendered headings or certify
the text layer's accuracy, layout, source language values or historical authorship.

## Correctness and independent record checks

Before source extraction, qualification covered22 literal fixtures; three
candidate-selection cases and invalid page controls; four ordered traversal
cases, a fail-stop exception and invalid counts; ten UTF8/cap/encoding cases and
invalid byte budgets; and exclusive project paths. Three actual installed
extraction calls used E777's preserved synthetic three-page PDF. No new fixture
PDF was authored. The actual frozen Python files also passed AST parsing.

The frozen separate checker reconstructs all stored text matches, exact
character offsets, candidate order, caps, page sequence, source bindings,
26bindings and all516 receipts, reproducing the sole page317 candidate. It did
not rerun source extraction. All completed guards returned0 with no
Disk154/NTFS140 events; owned child stages ended.

Both implementations share standard-library/PDF assumptions and the same
derivative's embedded text. They are not independent historical witnesses or
external peer review. The audit verifies the recorded procedure and outputs,
not OCR truth or the adequacy of a historical interpretation.

## Exposure, limitations and next step

All516 known-script journal pages were machine-exposed once. The previously
viewed first10 were included;506 previously unviewed pages were newly attempted
as embedded text. No new image view, rendering, network request, native corpus,
protected holdout or global dictionary. Only the selected short locator context
was inspected here; the article's printed body has not yet been visually read.

Preserve the full sweep as DEVELOPMENT evidence, raw source and output hashes,
empty results, noise and separate copy identity. Register fixed visual article
verification/reading before new pixels. Source rules, witness attribution and
operational completeness remain open. Structural fit is not translation; no
Voynich language, sounds, intended key, meaning or decipherment is established.
