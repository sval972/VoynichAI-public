# E1878 - Do whole-word joins and edge-fragment joins favor different signs?

## Decision

E1872 predicts width and spelling jointly using short complete
pieces and proper edges. E1875 finds that within-word sign
association helps the proper-edge forecast at fixed width.
Test a specific unresolved distinction. One account treats both
whole pieces and edge fragments as spelling material and predicts
that both joins favor the within-word association. A second treats
the whole-word branch as more like a recorded interword join and
predicts that it prefers the across-word association while fragments
still prefer the within-word one. No actual boundary is observed.

Park retuning strengths and a native inverse. E1877 is a separate
known-answer assessment. Its outcome does not train or tune any
model here. Exact E008 SHA history misses bounded coverage.
Reconcile with E008, E1866, E1868, E1872 and E1875. One exact
E008 derived TRAIN pass per phase. No raw, protected, historical,
image, outside or older payload access. No retry.

## Fixed forward models

Supply only the final role. Use E1872's short independent
component-width law, equal whole/edge branch choice, and BASE
full spelling and width law. Use E1875's paired within and
across sign maps and centered factor at strength .75. Apply
the factor at each cut using the exact sign marginals of that
branch and component widths. It preserves the full piece
marginals. Keep all width probabilities and cut probabilities
exactly equal among the forward branches.

- FLAT is E1872's forward mixed branch without sign association.
- SHARED uses WITHIN for both piece sources.
- SPLIT uses ACROSS for the whole-word source and WITHIN for
  proper edges.

At cuts where proper edges are absent, all models use the
whole-word fallback for that source. In SHARED and SPLIT that
fallback receives the same association as the model's whole
branch. Unsupported widths use BASE through the common mixture.
The three forward models share one mixture rate selected by the
mean of the three complete inner-fold final-word scores on
E1859's grid. No novelty, held width or held group enters fitting.

## Decision and checks

Require 25 groups and 200 novel finals per witness, a present
short stock and at least 500 paired opportunities per fitting
map, with the two maps distinct. Equal physical-group weighting,
2,000 group resamples, all single-group deletions, seeds 1878000
and 1878100 plus fixed panel and contrast offsets. A winner must
beat both forward alternatives and BASE by .025 bits on complete
novel-final score in full and each deletion, with positive
lower endpoints in both views. Require all-final mean of at
least -.025 against both alternatives. Report exact zero
width-only differences among forward laws, the width/spelling
decomposition, and score outcomes for every comparison.

Generate 19 final-word cohorts without supplying widths. Use
E1872's mean and both width-tail, novel-final, and whole-cut
frequency thresholds. Require the observed values inside
simulation extremes. Keep generation separate from the score
choice. A forecast preference identifies an association pattern
at the tested support, without establishing actual spaces or
the meanings of the recorded words.

Verify joint normalization and identical complete width laws,
exact fragment marginals, shared and split assignments, unsupported
widths, sampling, and both full-size invented phases. Expected
under two minutes, hard 300 s, 512 MiB and 16 MiB output per phase.
Checkpoint every fold and cohort. Retain original failures.
