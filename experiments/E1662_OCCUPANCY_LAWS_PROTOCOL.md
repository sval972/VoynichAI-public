_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1662 — Predict the count of i/e positions before seeing the word

## Bounded candidate decision

1. Select a comparison of two ways to explain occupancy, especially
   words with no i/e. E1653's conditional arrangement gain survived
   E1659 and E1660, while the absolute word geometry misses its
   zero-stretch rate by roughly 78–83 per 1,000. The E1651 score
   supplies actual stretch geometry. E1646 and E1650 select piece
   widths and contexts. They do not compare these occupancy laws.
   A separate always-absent state predicts an extra zero spike with
   binomial counts otherwise. Continuous prevalence variation
   predicts overdispersion across the entire count distribution.
2. Park third-stretch penalty fitting. E1661 has only four and six
   observed third-or-higher cases in the defined views and one
   failed gate. Lowering that study's floor is outside its scope.
3. Park wider physical anchoring. The eligibility screen remains
   empty for ordinary unprimed TRAIN pages.

## Input

Use one phase-matched E1653 TRAIN archive in each phase, with
checksums in the registration. Both bounded lookups return UNKNOWN.
The E1653 protocol, report and closure establish version and scope.
Later E1656 and E1659–E1661 passes were separately scoped and
closed. Use geometry, view, folds and the original conditional count
and arrangement fits. No new E008, raw, protected, images, external

## Models

For each original held-out fold, fit using other folds of that
view, separately by original role and length band 1–4, 5–7,
8–10, 11+. Only role and length are supplied when predicting.
Each component emits the number K of literal i/e positions among
L. Fit the following candidates by fixed grid maximum likelihood:

- BETA. Draw a word-level position probability from a Beta law
  with mean μ and precision c. Draw K binomial given that probability.
  Grid c={1/4,1/2,1,2,4,8,16,32,64,128,infinity}.
- SPIKE. Draw the always-zero state with probability π. Otherwise
  draw K binomial with fixed probability μ. Grid π={0,.09,.18,
  .27,.36,.45,.54,.63,.72,.81,.90}.
- CAT. Reuse E1653's off-fold length-by-role count probabilities,
  including its original eight uniform pseudo-events.

Both new candidates use μ={.01,.03,...,.99}. Empty fitting cells
use binomial μ=.20 for both. For likelihood ties within 1e-9 of the
maximum, choose the first candidate in ascending μ and then the
listed second-parameter order. Keep all models positive. Neither
new model receives spelling, sign count, surrounding text or
physical group as a predictive input.

## Frozen evaluation

Give each physical group equal weight after averaging held-out
word log scores within group. Compare BETA minus SPIKE, BETA
minus CAT and SPIKE minus CAT. Use paired group resampling
with 2,000 draws at 1662000 plus view index. A new family wins
only if it beats both alternatives by .02 bits per word with
positive lower endpoints in both views. Require 1,000 words and
20 groups per view. Report zero-count Brier loss descriptively.

Combine each candidate count law with the same E1653 frozen
CHAIN conditional arrangement law and predict zero, one, two and
three-or-more stretches and mean stretch count per 1,000. Retain
all per-view observed and expected rates. Complete rate adequacy
requires absolute gaps ≤5 for every measure in both views.
A predictive winner and rate adequacy are separate decisions.
The inference concerns typed sign geometry and these specified
latent count laws. Zero mass has no linguistic interpretation.

Qualify normalization, closed form versus recurrence, recovery on
owned expected histograms, independence of held-out counts,
actual full-size gzip and complete finalization. Hard caps 180 s,
512 MiB, 16 MiB final and 4 MiB progress per phase. Expected
under 30 s per phase. No retry, threshold or scope expansion.
