# E1982 - Forecasting an unknown final width from the recorded line interior

## Question

E1980 finds a negative terminal-width association at exact
ordinal stocks in both witnesses and sign-count methods. E1981
finds such an association in known writing. E1865 did not
resolve whether a fit predicts a matched assignment when both
final widths are supplied. Can an economical compensating law
predict an actual unknown final width on held manuscript groups,
and can it account for the observed terminal association?
A shared long-word tendency predicts the opposite dependence.

Compare three proper width laws on the same targets and with the
same observed word count, interior widths and paired donor access.
All omit first words. BASE uses comparable final widths alone.
COMPENSATE and SHARE change those exact baseline probabilities
using the same interior rank with one fitted slope and opposite
allowed signs. No spelling target, first word, full target
extent, physical measurements or genuine withheld manuscripts.

## Source and cohorts

One producer and one auditor pass only on E008 strict TRAIN,
SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal history UNKNOWN_IN_INDEX_COVERAGE. Manually reconcile
E008, E1865, E1976, E1979 and E1980. Their original passes stay
closed. Use the original E005 physical-group folds and separate
EVA and STA1 width counts, verified at intake on the same lines.
No historical input, archived scores, protected data, raw, image
or outside access.

Group by literal page and exact original word count K.
Every line in a stratum with at least two original lines is
an eligible target. Retain others with their reason. Provide
the actual noninitial interior sum B of the target. Local
donors consist of the other lines in the same stratum,
excluding the target's body and final from both stocks.
These are individually held-line forecasts. Donors can
overlap across different forecasts; grouping handles their
dependence. Require at least 100 targets over 25 physical
groups per witness, with geometry identical in both maps.

## Fitting and probability

For every held physical-group fold, build off-fold global
and exact-K empirical stocks of final widths and interior
sums. In the coefficient-fitting phase, similarly compute
each fitting group's features from the available outer-fold
training groups with its own entire group excluded. None of
the held fold enters any probability or coefficient fitting.
Same-page stock for every row always excludes the row.

Start each base law with a positive geometric distribution
P(x)=2^-x on integer x>=1. Blend with global training stock
with one unit of prior mass. Blend that law with the exact-K
off-fold stock at prior mass 20, and then with the same-K
other-line local stock at the same mass 20. Use the identical
three steps for B and for W, the exact final width. Exact K
with zero count backs off to global. This baseline and all
local masses are shared by the score arms.

Let x be the signed midrank of actual interior sum B under
its law, namely 2P(X<B)+P(X=B)-1. For a candidate final
width w, use the signed midrank r(w) of its baseline width
class. Keep singleton classes through the maximum empirical
final width available to that forecast. Above it use one
geometric tail class. Every exact width inside that class
retains its baseline relative probability. The mean signed
rank under the entire baseline is zero. The alternative
probability is q(w)[1+beta*x*r(w)]. It is positive and sums
to one. It charges the exact target width in the tail too.

Fit beta by maximizing equal-training-group mean log
likelihood in [-1,0] and [0,1]. Reuse the single optimum
on [-1,1] with projection to each half. This objective is
concave. Use 52 fixed bisection steps for an interior
optimum and retain boundary solutions. BASE beta is zero.
No rescaling, additional terms, after-outcome tuning or
post-hoc support choices.

## Frozen held decisions

Report equal-group proper score gains in bits per final.
Use E1938 fixed 2,000-draw group intervals and every
single-group deletion. Seeds 1982000 plus 100 per
witness/map, offsets 0,1,2 for COMPENSATE minus BASE,
SHARE minus BASE, and COMPENSATE minus SHARE. A forecast
winner must gain more than .02 at the point and every
deletion over both rivals, with a same-signed group range
in all four views. Otherwise report OPEN or UNASSESSABLE.

For absolute calibration, calculate each arm's exact mean
final width under the tilted law. Reconstruct the terminal
dispersion signal from the paired held interiors and these
means. The observed-minus-expected endpoint sums twice
the centered interior sum times final-width residual.
Scale by E1980's total independent ordinal dispersion of
the actual held widths, used only in evaluation. Include
all strata with positive scale, retain zero-scale cases,
and use offsets 10,11,12 for BASE, COMPENSATE, SHARE.
A winning arm is calibrated only if point, range and all
deletions fall inside ±.10 in all four maps. The fitted
law and the target-side evaluation remain distinct.

Demonstrate tail and full-law normalization, known answers
for opposite signed slopes, no target entry into local
inputs, held grouping, explicit means and both complete
invented phases. Verify frozen source-free dispatch.
Expected under two minutes per local phase, under 8 MiB
artifacts total. Hard 300 seconds, 512 MiB, 4 MiB result
and 1 MiB progress. Save group and fit checkpoints. Preserve
started-phase failures and close its unused exact passes.
No retry or backfill. Failure to predict these withheld
widths parks further variants of this specific width law.
Typed conditional forecasts do not identify historical
language, ink measurements or word meanings.
