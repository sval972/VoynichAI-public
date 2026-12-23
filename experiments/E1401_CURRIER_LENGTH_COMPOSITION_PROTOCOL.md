# E1401 — Do Currier cohorts predict the word-length mix at fixed line size?

Cycle 66 block 1. Freeze before the derived numeric and annotation passes.

## Bounded decision

1. Select a proper forecast of the unordered word-length composition given
   word count and total glyph count. A common length law and its exponential
   tilts give exactly the same conditional composition law. Cohort-specific
   changes to the relative length weights can yield a gain beyond line size.
2. Park the exact E1397–E1400 ordering and spread scopes. They do not predict
   the whole composition at the supplied counts.
3. Park new inscription evidence without an independent object and role.

E1155/E1157 assess length profiles while charging glyph extent. E1317 predicts
spelling at exact supplied lengths. E1400 tests local similarity in a single
size-adjusted spread statistic. The present endpoint is the entire unordered
length composition, with both line size counts supplied.

## Data and laws

Use E1397's phase-specific length archive and the E1142 annotation frame.
Verify exact line, locus, page, fold and group joins. Retain all 2,257 line
identities per representation, including unsupported grouped lines and
unknown or mixed annotations. Only unanimous A/B labels enter fitting or
scoring. Analyze complete literal EVA line lengths and the same E1397 grouped
eligibility separately. Preserve original line roles and word order in the
input but score the length histogram, including all word positions.

Fit three independent-draw length distributions outside each query fold:
common pooled A/B, separate A and separate B. Smooth every length from 1 to 64
with a half count. OWN uses the actual cohort's fit. OTHER uses its opposite.
COMMON uses the pooled fit. Condition all on K words and G glyphs. For a
histogram with counts h_l, the probability is the multinomial count times the
product of length probabilities to powers h_l, divided by the coefficient at
G of the length probability polynomial raised to K. This normalizes over all
compatible histograms. Multiplying each length weight by a constant times an
exponential in length leaves the conditional distribution unchanged. Report
the decomposition of OWN versus COMMON into joint histogram, total glyph
count and conditional composition gains. All three supply K.

## Support and outcomes

Require 50 lines in eight groups per cohort, all five query folds in the
combined population, and 200 fitting words from each cohort per query fold.
Apply each representation's joint gate before scores in either view. Use
equal physical-group bits per word and 2,000 paired resamples, seeds 1401000/1
literal and 1401002/3 grouped. COHORT_GAIN requires OWN to beat COMMON and
OTHER by more than .01 bits with positive lower endpoints in both views. A
SMALL_COMMON_GAP requires both full ranges for OWN minus COMMON within
[-.01,.01]. Otherwise unresolved. Literal is primary. Report cohort-specific
point gains as diagnostics. Differences within 1e-12 bits are numerical ties.
A gain can reflect role or vocabulary mix and
does not identify the cause of an annotation difference or a language.

## Verification and scope

One pass on each numeric archive and the same exact TRAIN annotation frame
per phase, four total. Producer uses probability convolution. Auditor uses
unnormalized integer polynomial coefficients and exact histogram mass.
Verify on invented normalized histogram sets, equal-tilt laws, planted shape
differences and fold isolation. Retain numeric line identities, counts and
scores. Cap phases at 90 seconds and 4 MiB per decoded input and output.
Preserve original partials and retire unused passes. No original frames,
raw, protected, external, image or earlier verifier access.
