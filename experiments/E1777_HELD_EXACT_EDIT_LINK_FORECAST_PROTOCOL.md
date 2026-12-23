# E1777 — Do mixed disjoint links predict actual cross-line spellings?

## Bounded decision

1. Select a held proper forecast. E1775 rules out exact
   copying at the observed one-edit rate. E1776 gives a
   constructive mixture of exact and edited links at both
   rates, using the scored rates to choose cell weights.
   Test whether weights learned from separate groups
   improve probabilities for actual words. A word law
   can match edit totals while linking the wrong words.
2. Park wider capacity envelopes and geometry choices.
   Reuse the fixed E1762 uniform link placement.
3. Park protected, historical and outside access. Use a
   single permitted derived TRAIN source.

## Frozen law and fitting

One E008 derived TRAIN pass per phase. Bounded SHA history
UNKNOWN, reconciled with E008, E1697, E1748–52, E1756,
E1760–62 and E1775–76. Keep their exact shared familiar
aligned slots, roles, spelling classes and physical folds.
Rebuild E1761's two off-fold word marginals, then apply
E1776's word-weight quantization and deterministic maximal
edit transport. Floor positive weights at one integer
unit before normalizing so every admitted word can receive
a positive complete forecast. No previous fit, result payload, raw,
protected, images, outside access or retry.

Use a round-robin matching over the eligible slots.
For a cell with n pairs and disjoint cap m, each pair
has exact-link probability (m/n)*theta_exact and edit-link
probability (m/n)*theta_edit. A corresponding round
generates independent linked pairs of its selected kind
and independent unlinked slots. Use an empty round with
the remaining probability. The two strengths sum to at
most .5, which makes the round probabilities valid.
The exact law copies a draw from p. The edit law is the
E1776 symmetric maximum-edit transport with unused
word mass on its own diagonal. Keep all pair and slot
probabilities normalized.

For each held fold build inner fits excluding both the
held and pseudo-target folds. Use equal reading, group
and then pair weights on inner groups. Estimate common
strengths by minimizing the squared two-moment errors
in expected exact and one-edit rates, scaled by .002
and .005 respectively. Solve the convex triangle problem
exactly, checking its three edges and interior. Round
strengths down to 1e−12 resolution before scoring. EXACT
and EDIT use their own axes. MIX uses both strengths,
and IID has neither. Fit no weight on the held spellings.
Require 20 groups, 10,000 pairs, 100 exact hits and
100 one-edit hits in each inner reading. Unqualified
folds fall back to zero, with four qualified folds
required for the decision.

## Held forecasts and interpretation

Score the complete conditional spelling of a hidden
slot given a word on another line. The symmetric pair
law gives the same log gain in either orientation.
Score all eligible pairs, including disagreements that
are neither identical nor one edit apart. Require the
same four support gates in each view. A proper winner
beats all rivals by more than .005 bits per target
with positive 2,000-group-resample lower endpoints
in both views. Compare exact, one-edit and exact-triple
rates separately with full and deletion tolerances
.002, .005 and .00025. Triple expectation uses at
most one linked pair in any three distinct lines.
No threshold, geometry or subgroup rescue. This is
conditional TRAIN evidence without historical order,
language or meaning.

Qualify the transport law, exact rate optimizer, full
normalization, held-fold routing, complete scoring and
exact triple expectation on invented data. Expected
under two minutes per phase, hard 180 s/512 MiB,
16 MiB output and 4 MiB progress. Save checkpoints by
fit and outer fold. Preserve failures and close unused
passes.
