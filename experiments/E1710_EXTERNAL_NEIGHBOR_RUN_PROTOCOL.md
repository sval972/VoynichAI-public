_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1710 — Does the neighboring word predict run length at fixed spelling?

## Bounded decision

1. Select a cross-word prediction test on actual run choices.
   E1702's within-word flank comparison misses its joint rule.
   E1703 finds genuine local alternatives at fixed scaffold,
   E1707 leaves terminal position unresolved, and E1709's
   fixed-code control misses their joint signature. A choice
   made independently within a word predicts no added advantage
   for the neighboring word after the scaffold is supplied.
   A cross-word association predicts repeatable held-group gain
   for at least one immediate edge.
2. Park complete-order rescue. E713 and E128 measure the
   actual meeting of word edges, while E1572 predicts full
   order with known words. Here both target edges and the
   entire non-run spelling are known. The target is inside
   the word.
3. Park protected and external sources. E1708 contributes
   no data, threshold or design choice.

## Fixed matched prediction

One exact E008 derived TRAIN pass per phase. SHA history
UNKNOWN, manually reconciled with E008, E1603, E1621 and
E1702–03/1707. Use strict internal i/e runs in a retained
word with an immediately preceding and following retained
word on the same line. No actual first word is used.
The outcome is exact length class 1, 2 or 3+.
Scaffold retains the complete literal spelling outside
the target run. The two edges are the previous word's
last sign and the next word's first sign.

Fit separately by witness, target sign and held-group fold.
Build a common prior from E1703's equally weighted SINGLE
and MULTIPLE probabilities, with the common position
prior. All fitting cells use one event per physical group,
scaffold and category, or per group, scaffold, category
and side-specific edge. No reuse of previous result payloads.
For each held event, take the smaller of its two edge-cell
sample sizes as the common additional weight m.
Blend the same scaffold prior with a probability vector
using weight m/(m+12). BASE blends the unconditional
scaffold category proportions. LEFT and RIGHT instead use
their matching edge-cell proportions. If either side is
unseen, m is zero and all forecasts coincide.
This matches support mass and extra smoothing exactly.

## Decisions, controls and scope

Keep all known-scaffold events, the subset with unequal
forecasts and both edge cells available, and the anchor subset
of that informative panel. Anchor requires the target and
both immediate neighbors to agree at consecutive universal
alignment positions in both readings. Keep separate novel
word diagnostics when supported. No count gates use effects.
Require known 200 events/20 groups, informative 80/12 and
informative anchor 40/10 in each witness. Novel support 50/10.

On the informative cohort, a given side needs >.05 bits/run
over BASE with positive lower group endpoint in both views.
Require positive mean on both known and anchored panels.
Call direction only when the same side also beats its rival by
views. Otherwise retain the context-only or unresolved decision.
If both sides pass BASE, keep both. Report expected category
rates and the E1702 rate margins. Use 2,000 fixed-score paired
group resamples at 1710000 + 100 witness + 10 sign + panel.
Keep i primary and e separate.

This supplies a scaffold, a run's existence and neighbors
already present in the line. It measures prediction of typed
length. Context gains may reflect copying, lexical choice
or writing convention. They give no syntax, physical unit,
historical order, language or meaning by themselves.

Exercise matched-mass probabilities, missing and constant
contexts, opposed invented directions, full metadata loader,
and full-size invented independent audit. Expected under
one minute per phase. Hard 180 s, 512 MiB, 16 MiB output,
4 MiB progress. No raw, images, protected, outside input or
retry. Preserve first failures and exact source identities.
