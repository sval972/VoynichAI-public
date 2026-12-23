_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1698 — Do differences between transcriptions persist across repetitions of a word?

## Bounded decision

1. Select matched marginal tests of recording dependence. E1603
   shows near relations can change with a transcription. E1605
   predicts each difference separately and finds limited value
   in word lookup. E1697 leaves the two learned edit sources
   unresolved jointly. Here the models assign identical individual
   disagreement probabilities, including the fitting spelling's
   known propensity. Independent recording predicts no extra
   joint changes. A shared convention can repeat on one page or
   persist across the physical group for the same source spelling.
2. Park more sign-affinity smoothing after E1697.
3. Park new source, physical and protected access.

## Exact input and matched marginals

Use pinned E008 derived TRAIN once per phase. SHA history UNKNOWN,
reconciled against E008, E1588, E1603–05 and E1697. Reconstruct
all 679 common lines and the 4,855 securely matched positions
using E1603's all-minimum-path alignment, with original caps.
Omit actual first words. Preserve both positions, literal and
grouped lengths, original roles and separate directions. The
binary event is that the other reading differs at this matched
position. Neither reading is supplied as the verified original.
No prior result payload, raw, image, protected role, outside

Use E1605 WORD for the fixed out-of-fold marginal p at every
position. It already conditions on the source spelling through
other-fold observations and on its role, literal length and
grouped length. Use the same p for all three models.

- IID draws changes independently.
- PAGE places repeated copies of a source spelling on a page
  in one block. With common chance eta the block shares a
  uniform rank U and changes at each position when U<p.
  Otherwise draw independently.
- GROUP applies the same block law to all repetitions of that
  source spelling in the physical group. A block is independent
  of blocks of other spellings.

The shared-rank contribution for an observed pattern is the
positive part of min(p over changes) minus max(p over unchanged),
with defaults one and zero. Add its weighted independent
component to get a positive joint law. All models preserve p.
PAGE and GROUP preserve each same-type within-page joint law.
Learn common eta per outer fold from the PAGE block score on
inner held-out pages in the other four folds. Fit their p from
the other three. Use grid {0,1/8,1/4,1/2,3/4}, equal-group bits
per repeated occurrence, and resolve ties within 1e-12 to the
smaller eta. No outer outcome enters either fit.

## Frozen assessment

Primary cohort includes all occurrences of source types repeated
within the physical group, selected without observing difference
labels. Require 500 occurrences in 20 groups, including 25
changes in 12 groups, per direction. Keep singleton scores and
positions in a separate complete ledger. Report same-type pairs
within and between pages. Require 100 of each across 10 groups
for the respective panel. Fit support also needs 100 within-page
repeated fitting occurrences across 10 groups in each outer fold.

Use 2,000 paired physical-group draws at 1698000 plus direction
index. A winner needs >.005 bits per repeated occurrence over
both rivals with positive lower endpoints in both directions.
Keep the direct GROUP minus PAGE effect separate.

Generate 49 binary cohorts per model/direction with seed
1698100 + 10000*direction index + 100*law index + replicate.
Compare the overall repeated-cohort change rate and both-changed
rates within and between pages for the same source type. Require
all observed rates within five per 1,000 and the generated
envelope in both directions. This generates binary differences
only. No corrected spelling or writing chronology is inferred.

Qualify exact joint normalization and marginals, deliberately
coherent and discordant examples, off-fold fitting, full-size
invented alignment and audit, and the native loader. Expected
under one minute per phase, hard 180 s, 512 MiB, 16 MiB final and
4 MiB progress. Preserve failures and retire unused passes.
No native retry or scope expansion.
