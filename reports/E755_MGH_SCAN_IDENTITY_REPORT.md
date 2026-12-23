_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E755 — The scan is Johnen's 1917 history

16 October 2026, America/Chicago. COMPLETE/CLOSED. P0 PASS; P1 byte/page-count
PASS; P2 identity-only PASS to one observer. Rule content remains unread.

## Plain-language explanation

**Question.** What is the unidentified scan already found in LR115?

**Approach.** Downloaded that exact file once, checked its bytes and page count
independently, then viewed only its first two scanned spreads.

**Finding.** The title page identifies *Kurzgefaßte Geschichte der Stenographie*,
by Dr. Chr. Johnen, published by Ferdinand Schrey in Berlin in 1917. It is a later
history, not the Mentz critical edition previously sought. Its contents list a
medieval transition section starting at printed page 12, including Latin word
shorthands attributed there to the twelfth/thirteenth centuries.

**Limitations.** We have identified a printed book, not verified its historical
claims or completeness. No medieval rule table or manuscript was read. One
observer's printed-page reading is not external verification. Contents dates
remain the author's claims. No Voynich language, key or decipherment follows.

**Next step.** Register a fixed reading of the book's relevant early chapters,
with pagination verified and all author claims kept separate from primary rules.
In particular, compare any attribution with LR115's already documented dispute;
do not treat Johnen's summary as independent proof of an inventor or date.

## Source and observations

The exact [MGH-hosted scan](https://www.mgh-bibliothek.de/dokumente/a/a147733.pdf)
returned HTTP200 with complete EOF: 3,956,716 bytes, SHA256
`dc10689a0cd8d2114b080ed16042d00c745a5eb4a7410fe24d6a98597ebcc4d7`.
Poppler and pypdf independently count 41 PDF pages. The file's embedded author and
title are blank; scanner creation metadata is not publication dating.

PDF page 1 contains a dark left cover/interleaf and the legible right title page.
PDF page 2 contains copyright material and the contents. The title-page imprint
and copyright both print 1917, internal agreement within the same source. The
author abbreviation is retained as printed rather than silently expanded. No
printed page number was confidently located on these two initial spreads.

The contents distinguish Greek tachygraphy, Tironian notes, a medieval transition
period, and later modern shorthand. This is a navigation lead only; no complete
or productive encoding rule is admitted by a contents entry. The source differs
from the 1911 Johnen title cited on the Haines opening page; do not merge editions.

## Verification, exposure and preservation

Preregistration commit `3a75383af`; frozen implementation commit `a4c9cab3a`, both
before GET. One request, no redirect/retry/search, then byte audit before parsers.
Two 144dpi full-page PNGs, each 1682 by 1189 pixels, viewed once at original detail;
no crop, OCR, text extraction or other page. Six source-local observation entries
are frozen with uncertainty. A second implementation checks source/render hashes,
geometry, page-count agreement, locators, caps and three clean storage guards.
It does not independently certify the observer's historical transcription.

The source and viewed pages are documentary/TRAIN-development exposure, not
pristine future evaluation. Raw bytes/error graph/metadata/PNG/receipts/frozen
observations remain in project. No native, DCS or CATMuS body; no source-language
