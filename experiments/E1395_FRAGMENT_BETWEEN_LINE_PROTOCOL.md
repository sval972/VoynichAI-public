# E1395 — Does fragment sharing exceed a reference that keeps spellings intact?

Cycle 64 block 5. Freeze before new derived TRAIN passes.

## Decision

E1394 found excess ordered interior fragments over independent glyph inventory
shuffles at both distances. Common within-word spelling rules can give that
result without an extra association between words on a line. A line-specific
fragment-sharing mechanism predicts excess after complete spellings are held
fixed. Select matched between-line swaps. E1173 measured whole phrase reuse,
and E1368 measured one-edit concentration with an unordered group reference.
Neither preserves the E1394 paired targets while testing ordered interior
fragments. Park more distance, reversal, and cohort-count variants.

## Frozen contrast

Use E1394's exact eligible triples and two E1165 strict literal EVA frames.
Check phase-specific E1394 identities, lengths, eligibility and original totals.
Keep the core of each word intact. Group matched triples by physical group,
donor length, target length, whether the remote donor is the second word,
and whether the target is last. The immediate donor is always interior in
these triples. Within a cell, consider every unordered pair of triples from
different lines. Compare the two actual target assignments with the assignments
after swapping the targets. Carry the two earlier words together on each
side. Every swap keeps both sets of complete spellings, lengths and roles.

Each lag's score counts matching ordered bigrams in the two interiors by
labeled slot occurrences. The primary score counts matches only for unequal
complete cores. When cores are equal, the primary score is zero and the
denominator is unchanged. Apply this rule equally to actual and swapped
assignments. Report the equal-core component and total as diagnostics, and
the total at each lag separately. Average both assignments over eligible
swaps per cell. Weight cells by the number of original matched triples
times their fragment-slot opportunities. Within a cell this reference weights
each triple by its eligible partner count. Average groups equally and express
effects per 1,000 opportunities. Discard no scored sign or zero.

Require 120 supported triples, 12 physical groups, 1,000 fragment-slot
opportunities per lag and 100 distinct-line swaps in each view. A cell with no
distinct-line swap contributes support information only. Stop before scoring
if either gate fails. Use 2,000 paired physical-group resamples, seeds
1395000/1. UNEQUAL_CORE_EXCESS requires both primary means >5 with both
lower bounds >0. UNEQUAL_CORE_DEFICIT mirrors it. SMALL_UNEQUAL_RESIDUAL
requires both primary ranges within [-5,5]. Otherwise UNRESOLVED. A positive
result leaves local context, morphology and copying as possible explanations.
It does not identify a production rule or a reading.

## Verification and scope

One pass on each of the two exact E1165 frames and the corresponding E1394
numeric ledger per phase, six total. Producer uses combinations and bigram
multiplicities. Auditor enumerates ordered cross-line pairs independently
and counts matches by explicit slot comparison. Check support, original
observed counts, exact score partition and invented same-line exclusions.
Retain numeric identities, cell counts and fractions without spellings.
Cap at 90 seconds and 4 MiB per decoded input/output. Preserve partials and
retire unused passes. No raw, protected, external, images, or old verifier
replay. Preserve the exact E1394 lag result.
