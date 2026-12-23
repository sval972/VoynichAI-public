# E1863 - Predicting ending widths with a complete fusion law

## Decision and input

Select removal of the supplied width from E1859. E1359 shows how
strongly length can affect full-line comparisons. E1474-76 tests
preceding-sign stopping and E1569-70 holds length fixed to isolate
order. Neither tests whether the component words in a fusion model
predict the width of an unfamiliar ending. E1275-76 scores disputed
masks with a separate count and length reference. Its 50 alternatives
have no known physical truth. Park another inverse test for that reason.
Park a larger cross-line model until the actual local comparison is
judged. The width question follows E1859 TRAIN only.

Exact SHA lookup for E008 misses bounded coverage. Reconciled with
E008, E1842 and E1859. Use one exact derived E008 TRAIN pass per
phase, with the same strict witness views and fold assignments.
No raw, protected, image, historical, outside or prior result payload.
Retain original failures and close unused passes without retries.

## Models and prediction

Supply the E1859 noninitial slots and their roles. Do not supply any
word widths or the total width of a line. Fit a role-width law on
outside-fold complete noninitial words. Use empirical counts plus
eight prior observations from the distribution 2 to the negative
width for positive integer widths. BASE generates a width from that
law, then the E1859 shared complete spelling at that width.

- CONDITIONAL FUSE uses the same fitted width law. At the final role,
  mix the E1859 conditional independent familiar-piece spelling at
  that width with BASE spelling. At unsupported widths use BASE.
- FORWARD FUSE draws from BASE or, at a final role with one learned
  probability, chooses two or three pieces with equal odds and
  independently draws complete fitting words at their empirical
  frequencies. Their concatenation supplies its own width.
- FORWARD SEQUENCE follows the same branch but draws an actual
  contiguous noninitial fitting sequence of the selected length,
  uniformly over its occurrences.

All three alternatives tune one mixture weight on E1859's fixed grid,
by complete final-word log score in the nested physical folds. No
final novelty selection enters tuning. Require both sizes to have
fitting support or report the affected fold unassessable. All models
retain open support through BASE. Novelty uses the full training
vocabulary, with first words allowed only as vetoes. Total noninitial
word count, roles, and page layout are supplied. No line-level
dependence is fitted.

If unconstrained fusion predicts the widths and letters together,
FORWARD FUSE should retain the gain over BASE and FORWARD SEQUENCE
and be competitive with CONDITIONAL FUSE, which gets a separate
fitted role-width distribution. If unconstrained fusion's long
component words are implausible, the width score and generation
may fail even with a conditional spelling gain. This tests the
literal independent-draw rule. An encoding that actively controls
component lengths could still give a different outcome.

## Frozen decision

Primary joint score on novel finals, with all-final complete score,
all-final width-only score and conditional spelling difference
reported separately by the exact chain rule. Require at least 25
groups and 200 novel finals per witness. Equal-group score, 2,000
physical-group resamples and all single-group deletions. Seeds
1863000 + 100 times witness index, plus the panel and contrast
indices defined in code. FORWARD FUSE must beat both BASE and
FORWARD SEQUENCE by .025 bits on novel finals in the full point and
all deletions with positive resample lower endpoints. Against
CONDITIONAL FUSE the .05-bit noninferiority margin applies to
novel-final complete scores and all-final width-only scores in
the point, all deletions and the lower resample endpoint.

Generate 19 cohorts per model with the same held slots and roles.
Report E1859's novelty, edit and cross-role exact metrics. Also
report mean final width and rate of final width at least eight,
using equal group means. Final novelty and both width summaries
must be within the simulated extreme range and within .25 signs
for mean width, .03 for rate of width at least eight, and the
E1859 tolerance for novelty. If the forward rule misses, report
which of score, width or generation accounts for the miss, and
whether conditional fusion still passes its novel-final comparison.
Only the prespecified full conjunction is a forward success.

Check width support and normalization, producer/auditor agreement
using direct composition versus independently enumerated width
contributions, exact score decomposition, known favorable and
unfavorable cases and both full-size invented phases. Local CPU
expected under two minutes per phase, hard 300 seconds, 512 MiB
and 16 MiB output. Save progress after each fold and cohort.
