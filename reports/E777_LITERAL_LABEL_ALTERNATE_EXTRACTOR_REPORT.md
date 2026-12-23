_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E777 — Two retained printed readings differ; cause remains unresolved

17 October 2026. Registered `2d75231fa`; qualified code and independent checker
frozen/committed `0cab0bbcc` before views. E776 remains closed failed preflight,
P0 partial, zero source exposure. E777 is a separate completed scope.

## Plain-language explanation

We needed to check whether an earlier note had accidentally given the wrong
Latin word beside a reference number. We revisited only the two previously
read printed pages, wrote down the visible words before consulting extracted
text, and then used two programs on each selected PDF page. The old note agrees
with the visible Mentz sentence: `60 veritatis`. The Schmitz table visibly reads
`60 veritates`, with `64 veritatis` elsewhere. Thus the difference remains in
our readings of the retained printed sources, rather than disappearing when
the old observer summary is checked. This does not identify which historical
publication, reference, edition or interpretation caused it. We must keep the
two sources separate and cannot silently change either word. A useful next
step is a source-specific control using explicitly located printed signs and
labels, with no claim that these establish rules for reading Voynich text.

## Fixed observations and machine results

| Source | Frozen manual literal reading | pypdf | pdfplumber |
|---|---|---|---|
| Mentz1931 PDF11, printed378 | `60 veritatis` | same literal adjacency signal | NO_SIGNAL |
| Schmitz1893 PDF127, Tab2 | `60 veritates; 64 veritatis` | NO_SIGNAL | both literal adjacency signals |

Manual notes were frozen before all four source-text children. Mentz's requested
original3232×5170 image was tool-resized to2520×4032; the full page was visible
and the requested token readable. Schmitz1058×1790 was delivered unchanged.
Exactly one unblinded repeat full-page view each, no new distinct page, new
render/crop/zoom/enhancement/OCR/network. No image was reopened after text.

Four outputs were retained byte-for-byte, including punctuation, imperfect
OCR, glyph-like garbage and changed ordering. NO_SIGNAL is failure of the
frozen number-before-word adjacency rule to match, not absence of the word,
an unreadable PDF, or a contradiction of the visual reading. Mentz pdfplumber
reorders number and word groups; Schmitz pypdf fuses glyph OCR between numbers
and labels. These are post-result descriptions of retained strings, not an
altered matcher or a new successful gate. No flattened-text match alone proves
geometric row membership. Both programs consume the same embedded text/OCR
layer, not two independent witnesses or independent visual corroboration.

## Scientific correctness and provenance

P0 PASS_SCOPED_CORRECTNESS_AND_PROVENANCE; P1 MANUAL_LITERAL_STATUS_ONLY;
P2 EMBEDDED_TEXT_SIGNAL_ONLY. Final discrepancy flag remains
UNRESOLVED_CAUSE_NO_HISTORICAL_ERRATUM. The new source-specific manual readings
and the old E770 paraphrase are separately preserved; no old record overwritten.

Source-free qualification:24 independently specified literal fixtures with a
separate character-walk implementation; three pypdf and three pdfplumber fake
selected-page traps; eight pypdf invalid-index/container controls, six plumber
invalid-index controls plus two selected-page mismatch controls, five path
controls. Actual installed APIs passed six selected extractions on a generated
three-page PDF with independent expected unique markers; no unselected marker
was returned. Versions pypdf6.10.0/pdfplumber0.11.9/pdfminer.six20251230. This is
orchestration qualification, not historical OCR accuracy.

The separately frozen final checker imports no producer, recomputes literal
signals, checks35 frozen bindings, source/image/render geometry, manual-before-
text ordering, fixed four child commands/receipts/output hashes, caps and ended
children. All completed E777 guards return0 with no Disk154/NTFS140/stop reason;
text parent guard5.10sec, every child ended. No retry/install/GPU/Azure. This is
independent paleographic reader.

## Limits, preservation and next decision

The bounded visual evidence supports saying the retained printed readings
differ. It does not establish a historical error, intended correction, shared
glyph identity, semantic homography, chronology, or complete productive encoder.
Do not use the Mentz reference60 as an uncontested `veritatis` label for the
Schmitz table's row60. Use source-local labels and explicit supplied regions
if a new known-script graphical control is registered.

Raw Mentz SHA256 `9ea09b12e0c0e0683698f8703a4bc7de793bd0df7ccead0c009f7f170cde7ef7`;
Schmitz SHA256 `83b0dd56eb58760bd419798a8049afbbd47b7422f3980cf4e4ea161f2f535bcf`.
All four output hashes are in the independent audit and receipts. E770PDF6unread
and all previous failed/partial gates remain. CNT392vs394/catalogue132tables
unresolved. No native/DCS/CATMuS protected body or new native image, pristine
evaluation, language/sounds/key/meaning/translation/decipherment established.
