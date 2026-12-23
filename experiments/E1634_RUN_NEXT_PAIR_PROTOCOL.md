_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1634 — Predict the count and the following sign with matched marginals

## Exact targets

Use only the pinned E008 strict derived TRAIN conversion once per
phase. The bounded checksum miss is reconciled through E008, E1588
and E1613–33. Keep both strict witnesses and original line identities.
Omit actual manuscript word one. No earlier payload, protected

Within each retained lowercase word take every maximal literal i
or e run with a following sign. Hide the run and that single sign.
Retain terminal runs without a following sign as exclusions. Give
all models the run's letter, word role, size and boundary presence
of the visible remainder, and the immediate visible flanks outside
the two hidden parts. The rest of the word stays visible.
The count menu is 1, 2, 3, 4, 5, and 6 or more. The following
letter can be any of the other 25 lowercase signs. Preserve the
exact raw count. No total word length, target sign or actual
combination is supplied. The 150-way complete menu remains fixed.

## Complete laws

Fit separately by run sign outside the entire query physical fold.
BASE multiplies count and following-sign marginals at the same
retained role, visible size and presence of the outer boundaries.
Each category has a half count. Collect the ordered pair counts at
the same shape with both exact outside flanks. Remove all fitting
records of the complete masked remainder. Let N be the remaining
count, Q the normalized pair distribution and Q1/Q2 its marginals.
LATENT uses a mixture of 8/(N+8) BASE and N/(N+8) times Q1Q2.
COUPLED uses the same mixture weights and Q instead. The two
mixtures have exactly equal individual count and sign probabilities.
At N=0 all three laws equal BASE. The unseen-shell cohort has no
exact remainder at the fitting shape.

## Frozen support and decision

Require at least 150 targets in 15 groups and 50 unseen targets
in 12 groups where Q differs exactly from Q1Q2, in each witness.
If supported, score all and unseen queries, including immobile
cases. Use equal-group correct-pair log2 gains and 2,000 paired
draws at 1634000 plus 100 times view index, ten times sign index
and cohort index. Favor a law only if its gain over both rivals
exceeds .02 bits with lower range above 1e-10 in both cohorts and
both witnesses. Report signs separately. An advantage isolates
conditional pair prediction, with no physical-unit inference.

Verify all 150 positive probabilities and exact marginals in a
known-answer table, complete mask exclusion, unseen support,
actual gzip JSON Lines and full saved audit candidate. The
original owned fixture misplaced two cases at different word roles.
Its original result and the corrected synthetic input are preserved.
Expected under a minute per phase. Hard caps 180 s, 512 MiB, 16 MiB
final and 4 MiB progress. Preserve first failures and retire
unused passes. No retry, retuning, source or endpoint expansion.
