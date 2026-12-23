# E1772 — Which model predicts a third word when both models agree on the pair?

## Bounded decision

1. Select a predictive comparison. E1771 finds a constructive
   copy match and open relaxed anchor capacity on the same
   three-line rates. Those fits can depend on the observed
   target rates. Test whether the underlying alternatives
   predict a withheld third spelling from two equal observed
   spellings when the two-word law is identical. Disjoint
   copies link at most two slots. Persistent anchors can
   favor the same spelling in all three.
2. Park further adaptive rate envelopes or smaller margins.
   E1768–71 leave broad capacities open.
3. Keep historical calibration complementary after a
   manuscript-level predictive distinction. No historical,
   protected, physical or outside input in this block.

## Exact sources and models

Use one E008 derived TRAIN and one E1761 authored parameter
receipt pass per phase. Check both exact SHAs and histories.
Reconcile with E008, E1697, E1756–57 and E1760–62, E1764,
E1770–71. Read only the frozen E1761 rate parameters for
prediction. Exclude both payload paths from preflight hashes.
Retain the exact common familiar aligned words and role,
internal-i class, physical fold and line assignments.

Use the E1762 uniform cross-line disjoint-link law. At a page
cell with n eligible pairs and maximum disjoint matching m,
every pair has copy probability pi = theta*m/n. Theta is the
frozen off-fold E1761 estimate. The uniform law is realizable
by E1762's round-robin matchings. Within a three-line triple,
no two distinct copy links can be active. Compare it with
two explicit anchor laws, both using the same fixed off-fold
word distribution p for anchor draws and residual draws.

- COPY uses that uniform law.
- FOCUSED draws one anchor with weight sqrt(pi).
- DIFFUSE draws K = floor(1/pi) independent anchors of equal
  weight sqrt(pi/K). The unused mass draws directly from p.
- IID uses the same p without links or anchors.

When pi is zero all models reduce to IID. Anchor weights sum
to at most one and their squared sum is exactly pi. COPY and
both anchor laws therefore give every two words in the cell
exactly the same joint law, not just the same repeat rate.
They differ in third-order dependence. For a visible equal
pair w,w the target assigns probability q to w. Relative to
independence, the joint triple numerator for w,w,w is
1 + 3*pi*(1/p[w]−1) + s3*(1/p[w]²−3/p[w]+2),
with s3 zero in COPY and the sum of cubed weights for anchors.
The equal-pair denominator is 1 + pi*(1/p[w]−1).
Multiply the ratio by p[w] to get q. Conditional on a
different spelling, every model uses the same normalized
remainder of p. The binary log score differences equal
the complete conditional spelling log score differences.

## Frozen evaluation

Use all projections of three distinct lines with two equal
observed context words. The third word is withheld. No
chronology is supplied. This is a conditional forecast on
adaptive TRAIN in held physical folds, with familiar
membership and layout given. Require 20 groups, 1,000
equal contexts and 50 matching third words in each view.
Require a winner to beat each rival by more than .005
conditional bits per target with positive lower endpoints
in both views, from 2,000 paired equal-group resamples.
Report all contrasts and fixed-context expected third-match
rates. Require the latter to be within .015 of observed in
both full views and every single-group deletion separately.
No subgroup rescue, word-law refit or change to E1761 weights.
Predictive and calibration decisions are separate.

Qualify all pair and triple probabilities by direct small
finite mixtures, exact same-pair projections, complete
normalization, fold routing and full invented audit.
Expected under one minute per phase, hard 180 s/512 MiB,
16 MiB output and 4 MiB progress. Preserve original
failures, close unused passes and allow no native retry.
