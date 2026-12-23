# E1397 — Do neighboring words have similar lengths at fixed line inventory?

Cycle 65 block 2. Freeze before the exact derived TRAIN frame passes.

## Decision

Select a word-length order comparison with established broad support after
E1396's sparse exact spellings. A local smoothing or alternation rule predicts
neighbor distances different from the exchangeable reference. A rule that only
allocates lengths by broad position can produce a whole-line effect while
leaving word order within each part exchangeable. E1188 tests the previous
length as a duration predictor. E1361 measures glyph lengths of whole lines,
and E1264 fixes word lengths while permuting words. This comparison tests the
observed length order itself. Park exact recurrence variants.

## Frozen comparison

Use the exact E1165 strict TRAIN EVA frames. Hold the first, second and last
word positions out of the comparison. Split the remaining interior length
sequence into an early half of floor(n/2) and a late half of ceil(n/2).
Score adjacent length differences only within a half. Keep all original line
and slot identities. Primary units are literal EVA codepoints. Separately
repeat the same calculation using E1182 grouped units, excluding the entire
line from that representation if any word cannot be segmented. These are
transcription length measures, with no assumed physical sign interpretation.

For a half of size m >=2, the expected sum of absolute adjacent differences
under uniform order of its labeled lengths is twice the sum of absolute
differences across its unordered length pairs divided by m. The whole-interior
reference supplies the same scored positions, but assigns any ordered pair of
distinct lengths from the whole interior inventory to each scored edge. Use
the total scored edge count to express both references. Keep the exact
partition of whole-reference residual into the difference between references
and the half-reference residual. Positive residual means neighbors are closer.

Require 120 edges in halves of size at least three with nonconstant lengths,
across at least 15 groups, for both views and both representations before
scoring. Keep invariant edges in the final denominator and preserve zero-edge
identities. Use equal-group average glyph differences per scored edge and
2,000 paired group resamples, seeds 1397000/1 literal and 1397002/3 grouped.
Report smoothing when both half-reference means exceed .15 with positive
lower bounds, and alternation at the mirrored criterion. Report a small
residual if both ranges fall within [-.15,.15]. Give separate decisions for
each representation. Otherwise unresolved. This is a comparison with a
conditional ordering reference. Residuals can reflect finer positional
preferences or local writing constraints as well as word-to-word dependence.

## Verification and scope

One SHA-bound pass on each exact E1165 TRAIN frame per phase, four total.
Reuse E1361's direct pair sum and independent sorted-prefix calculation.
Verify against exhaustive labeled permutations of invented length sequences,
including repeated lengths, empty halves and an invariant two-word half.
Keep numeric line records and exact counts without spellings. Cap each phase
at 90 seconds and 4 MiB per decoded input/output. No original sources,
protected data, images, external access or earlier verifier runs. Preserve
partial outputs and retire unused passes after failure.
