# E1891 - Does learned edit strength transfer at exact familiarity?

## Decision

E1890 shows capacity at the recorded widths and exact E1889 familiarity
labels. Complete prediction might learn an edit strength that also
reproduces the neighbor rate. Alternatively, a strength large enough to
reproduce the rate might harm held spelling forecasts by reallocating
too much probability to implausible pairs. Compare strength chosen by
rate, strength chosen by full line likelihood, and independence, all on
the same spelling probabilities and with the same supplied annotation.
This closes the capacity question with a held assessment before further
variants of this link.

## Scope and comparison

Use the same E008 derived TRAIN archive as E1890. Its SHA is
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The bounded history lookup returns UNKNOWN. Reconcile with E008 and
E1752, E1886, E1888, E1889 and E1890. Register one new producer and one
auditor pass. No retry, protected data, historical data, raw sources,
images or outside access. Verify exact E1889 geometry and all counts
for adjacent familiar pairs on each held cohort.

Use E1890's MIX spelling law conditional on width and exact
outside-fit familiarity. All familiar words in the representable
outside-fit stock qualify, including words seen only in openings.
Every model receives exactly the same widths, labels and geometry.
For every outer held fold use the next cyclic fold for strength
calibration. Fit provisional MIX outside both folds. Give the
calibration fold its exact familiarity labels relative to that reduced
fit. Refit MIX on all outer fit groups and use the calibrated strengths
on the held fold. Never use held identities to tune its strength.

Apply the same E1890/E1888 centered kernel at every familiar-familiar
edge. The factors preserve the one-slot marginals. At other edges they
equal one. IID has strength zero. SCORE maximizes complete conditional
line log likelihood per noninitial slot with equal physical group
weight. The optimization uses the monotone score derivative and 45
bisection steps over [0,.95]. RATE instead solves the affine edit-rate
equation on its calibration cohort, clipped to the same interval.
Compare complete line log probabilities by their differences, for which
the identical independent spelling term cancels. Measure expected one
edit and exact-repeat rates analytically on the same familiar edges.
Between-line expected pair rates are invariant because lines remain
independent with the same slot marginals.

## Decisions and qualification

Require 25 familiar edges and three groups at every calibration, and
200 edges and 20 groups in each held reading with literal familiarity
agreement. Use equal physical groups, 2,000 group draws, all one-group
deletions and seeds 1891000 and 1891100 with metric offsets. A joint
pass requires a conditioned link to beat IID by .015 bits per original
noninitial slot at the point and every deletion, with a positive
interval, and to match the observed familiar one-edit rate within .005
at the point and every deletion, with the interval covering zero.
This is a calibration screen. Report exact-repeat changes separately.
A tradeoff requires RATE to pass the rate screen while SCORE misses it,
and the whole group interval for RATE minus SCORE held log score to be
negative, in both witnesses. Otherwise retain the open comparison.
The labels and widths remain supplied under every outcome.

Verify known likelihood and rate strengths on contrasting small
examples and complete separate full-size invented phases. Expected
under 120 seconds per phase. Hard 300 seconds, 512 MiB and 16 MiB
result limits. Checkpoints by fold, with original failures retained.
