# E2115 — Do within-word sign rules predict the first two signs after an ordinary space?

## Question and competing predictions

E2114 leaves the allocation of typed context within
possible chunks versus across their boundaries unresolved.
Test a distinct boundary, the recorded space between
two words on the same line. If short-range sign choice
continues across these spaces with the same law as
inside words, its conditional choices should predict
the next two signs from the preceding two. A boundary
with its own starting rules predicts a gain for a separate
head law. A law can have distinct first-sign frequencies
and still share ordering information with a continuous
one. Include a calibrated carry alternative to test that.
A separate previous-y alternative represents the
specific boundary cue established on TRAIN in E1109.

E1930 concerns physically linked lines. E1931 supplies
two widths and compares observed physical breaks with
ordinary gaps. E1924–26 score whole unspaced lines.
E2100 tests a last-sign effect on the second sign while
holding first-sign probabilities equal. Here the task
is both head signs with the same exact next-word
inventory, suffix, stock and common predictive body.

## Shared information and fitted laws

Use the strict derived E008 original noninitial slots
and canonical checks. Keep adjacent pairs from the same
original line only. Both must be recorded noninitial
words with no missing intervening index. The donor needs
at least two typed signs. The target needs width at least
five. Use original role, fold and separate EVA witnesses.
Give each model the two actual literal signs at the end
of the target, all counts of the preceding target signs,
its width and its fitting-vocabulary status. Candidate
heads and the remaining free positions vary jointly.
The actual head signs are withheld. Enumerate distinct
orders of the free inventory, censoring over 4,096
before stock membership. Keep structural, compute and
head-singleton reasons separate. Comparisons retain
all original 5,000/12,676 slots in the record.

Fit the E2089 longer literal law on all off-fold
noninitial words from the four fitting folds. Beginning
at sign three use this same complete body law, including
its transitions into the given suffix. STOP after the
fixed suffix is constant and cancels. Multiply by the
same E2109 position weights for free body signs from the
third sign up to the suffix. The first two positions use
only the head law. Widths absent from position fitting
use the shared role-level fallback. No previous word
information enters the body. Any learned gap table uses the same off-fold
adjacent opportunities by target role. A second
word has no earlier noninitial word and remains
counted without a head score.

- RESET estimates an unconditional head-pair table from the training head observations, with 20 uniform pseudocounts across all pairs.
- CONTINUOUS uses the within-word two-sign law's conditional choice rows for the two emitted signs, continuing through the seam from the exact preceding pair. Normalize each row over literal signs, conditioning on continuation. No fit at the seam.
- ADJUSTED_CONTINUOUS multiplies RESET by the ratio of the actual-donor CONTINUOUS head weight to the mean CONTINUOUS weight over the fitted role-specific donor distribution. This preserves the fitted head scale when the ratio is one. It is a candidate-class weight, without an assertion of exact common marginal probabilities after conditioning.
- AFTER_Y uses the actual training head count table separately for donors ending in y and all other donors, each shrunk toward RESET by 20 pseudocounts. No other donor feature or fresh effect from protected data.

For each admissible typed head pair, sum the common
body weight over all matching candidate strings within
the right fitting-stock class. Multiply by the chosen
head weights and normalize on this exact finite head
support. Decompose log probability into the first sign
and the second given the first. First or second choices
with singleton support contribute exactly zero bits.
This is a normalized head forecast, without claiming
a generative account of word boundaries.

## Frozen decisions

Primary CONTINUOUS minus RESET for the whole head
pair on FULL. Require 300 informative slots across
20 physical groups in each view. A common negative
favors the separate start law and a common positive
favors the continuous law. Common practical equivalence
is distinct. Require the same decision in both views;
mixed and unsupported outcomes stay distinct.
Additional contrasts are ADJUSTED_CONTINUOUS minus
RESET, AFTER_Y minus RESET, and ADJUSTED_CONTINUOUS
minus AFTER_Y. They test transfer of the continuous
ordering pattern after accounting for the role-specific
head scale and the specific preceding-y cue.
No companion changes the pure continuity verdict.

Retain unfamiliar, familiar and first- and second-mutable
companion rosters with 150 slots in 15 groups.
For each panel report pair, first and second-given-first
scores. A first-mutable slot has multiple possible first
signs. A second-mutable slot has multiple possible second
signs given the actual first. Equal-group means,
2,000 paired resamples, every deletion and .02-bit
point/deletion guard. Seeds 2115000 plus 1000 per view,
100 per panel, 10 per component and contrast index in
the orders listed above.

## Verification and custody

Exact registration for one fresh producer and auditor
pass of strict derived E008. Source-history SHA returns
UNKNOWN in the bounded index. Known reuse reconciles
to E008, E1109, E1931, E2100 and E2109. Previous scopes
and passes stay closed, with no raw, images, protected,
external, historical or prior result body access.
Tiny exhaustive independent head and remainder sums,
positive normalized tables and original adjacent line
identity controls. Both full invented pipeline phases.
Hard cap 240 seconds and 768 MiB per phase, 1 MiB
progress and 8 MiB encoded results. Checkpoint by
physical group. Preserve first native failure and retire
unopened passes without replay.
