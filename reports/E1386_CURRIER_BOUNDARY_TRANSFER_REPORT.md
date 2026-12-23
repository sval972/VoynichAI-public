# E1386 — Exact-spelling support is too sparse for cross-Currier q/y transfer

Cycle 63 block 1. `UNASSESSABLE_SUPPORT`. Independent count audit passed.

## Plain-language account

Earlier work found a link between a word ending in y and the next word starting
with q, even when the rest of the second word, the page and the line position
were held fixed. We asked whether the strength of that association learned in
one Currier cohort predicts the other. The test needed both cohorts to supply
enough examples where the two flags could actually be rearranged.

ZL Currier A supplied only 18 informative occurrences across three groups,
below the preset 40 occurrences and four groups. The study gives no verdict on
transfer or a cohort-specific effect. The earlier combined result remains
valid within its own scope, but its informative examples mostly came from
Currier B. A separate test could ask whether an entire glyph-junction law
generalizes across cohorts while letting them have different glyph inventories.
That would answer a broader question with a different evidence requirement.

## Frozen support and closure

| Witness / cohort | Informative occurrences | Strata | Physical groups | Folds |
| --- | ---: | ---: | ---: | ---: |
| ZL A | 18 | 6 | 3 | 2 |
| ZL B | 368 | 80 | 12 | 5 |
| ZL unknown or mixed | 34 | 8 | 1 | 1 |
| IT A | 113 | 31 | 12 | 5 |
| IT B | 1,485 | 242 | 14 | 5 |
| IT unknown or mixed | 0 | 0 | 0 | 0 |

ZL A missed all four evaluation minimums and the fitting minimums. IT met
both. The count audit reconstructed all 12,719 strata and 17,676 boundary
occurrences, with the original OR2 gains reproduced before partitioning. The
two output digests agree. No cross-cohort scores or fits were saved.

The frozen implementation evaluated each witness's local gate before the joint
gate. It therefore computed IT fits and scores transiently before discarding
them, contrary to the intended gate order. The original code, ledgers and
receipts are preserved. No IT effect is reported or used to select follow-up
work. A future two-witness study should evaluate the combined support gate
before entering either fit. All six derived TRAIN file passes closed under
`9dd67c88b6`. No intermediate breakthrough, reading or language evidence.
