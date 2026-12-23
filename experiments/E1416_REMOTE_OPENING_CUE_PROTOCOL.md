# E1416 — Does the first word's ending help predict later q openings?

Cycle 69 block 1. Bounded decision packet:

1. Select a line-onset cue versus an equally simple early-word cue
   and a local junction baseline. A persistent state marked at
   line onset predicts a benefit from the first word. A generic
   early-tail state can instead make the second word equally
   informative. A local junction law predicts little added benefit.
2. Park another recency or donor test after E1411–E1415.
3. Park acquisition without an independently constrained object.

E1107 forecasts whole words. E1180 hides the first word, spaces,
and count while testing leaf-level profiles. E1342 predicts the
second glyph using nearer and two-back endings. E1138 tests prefix
glyph transfer in a different complete forecast. This test gives
two observed remote cues the same capacity and predicts only later
literal q openings. It does not predict word length or boundaries.

Use exact E1165 TRAIN frames. Score words four through penultimate
inclusive. Baseline cell supplies the full previous terminal glyph,
the exact target word length and whether the target is in the
early or late half of the scored span, with early smaller if odd.
Outcome is literal initial q. FIRST adds whether word one ends in
y. SECOND instead adds whether word two ends in y. Both cues are
distinct from the previous word. BASE fits the cell in other folds
with half counts on q and other. FIRST and SECOND each fit their
binary partitions with eight pseudo-observations from BASE.
Score all targets, including sparse cue cells.

Require 300 targets in 15 groups where each value of both cues has
at least five off-fold examples in the target's cell, per witness.
Gate jointly before effects. Equal physical-group bits per target,
2,000 paired resamples, seeds 1416000/1. FIRST_GAIN or SECOND_GAIN
requires the named model to beat both rivals by >.01 bits with
positive lower endpoints in both views. SMALL_FIRST_GAP requires
both FIRST-minus-BASE ranges inside [−.01,.01]. Otherwise unresolved.
Treat group means within 1e-12 bits of zero as zero before resampling.
This can detect conditional predictive structure. Layout, vocabulary
and transcription differences remain possible explanations.

Four exact E1165 derived TRAIN passes. E1404 history and E1165,
E1342 and E1414 records establish reuse. No raw, annotation,
protected, image, external or earlier verifier access. Use direct
and subtractive counts, and float and exact rational scoring.
Test position, normalization, fold isolation and numerical ties on
owned fixtures. 90 seconds and 4 MiB per archive. Preserve original
failures and retire unused passes.
