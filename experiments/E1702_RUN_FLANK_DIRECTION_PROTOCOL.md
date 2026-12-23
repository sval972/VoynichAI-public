# E1702 — Which neighboring sign predicts an internal run's length?

## Bounded decision

1. Compare a following-sign association with a preceding-sign
   association at equal model budget. E1622's existing grouping
   crosses the right boundary for most repeated i runs. E1623
   preserves the duration discrepancy when those exact pieces
   are supplied. E1628 learns pieces but underproduces doubles
   with those boundaries hidden. A grouping convention makes
   a directional prediction that can be tested without feeding
   the convention to the predictor. A direction-neutral length
   rule with only position predicts no added directional gain.
   Left-only association or similarly useful flanks remains
   possible.
2. Park fresh latent grouping or whole-word fitting. A larger
   grammar would obscure which observation helps and consumes
   information beyond the matched comparison.
3. Park further hypothetical edit budgets. E1701 settles the
   two exact breakpoints on its scope. No new physical access.

## Frozen cohort and models

Use one pinned E008 derived TRAIN pass per phase. SHA history
UNKNOWN, reconciled against E008, E1603, E1621–23, E1628,
E1640, E1650, and E1699–1701. Keep source identities separate.
Use strict words after the actual first word and maximal literal
i/e runs with a preceding and following sign inside the word.
Predict length category 1, 2 or 3+. The models see neither
actual run length, total word width, word identity nor canonical
piece membership. Use position cells defined by the counts of
signs strictly before and after the run, capped at three, and
whether the word is the last retained word on the line. Run
existence and boundaries outside it are supplied.

Fit separate predictors by sign, witness and TRAIN fold. BASE
learns the position cell against the pooled training categories,
which have one pseudo-event per category. LEFT and RIGHT add
the immediate sign on one side to the same cell, each shrunk
toward BASE. Use a fixed concentration of 12 for each of the
two cell levels, including empty-cell fallback. The two flank
models use the same alphabet and degrees of freedom. Normalize
the three categories exactly. Test only on unseen physical
groups in the existing folds. Report the full witness panels,
words absent from all fit-fold retained tokens, and the exact
anchor subset from universal alignment. Exact anchors are
scored using each full-witness fit, with no pooling or double
counting as independent evidence.

## Decision and verification

Primary i directional gain needs RIGHT versus LEFT and BASE
each above .05 bits/run, with positive lower group-resample
endpoint in both full views. Require positive mean direction
and improvement over BASE on both exact-anchor views, and
the same in both novel-word views when supported. Left
preference uses the mirror rule. Each full and anchor panel
requires 200 events, 20 groups and 25 events in each of classes
one and two. Novel panels require 100, 15 and 15 respectively.
An unsupported anchor or full panel prevents a directional
decision. Unsupported novel panels remain explicit.

Keep equal-group expected and actual class rates. Report
whether each model gets within .05 on the double rate and .02
on the 3+ rate, separately from the score decision. Use 2,000
paired physical-group resamples. The e result is separate.
Positive results compare conditional forecasts only. An
asymmetry may come from ordinary spelling, lexical context,
or recorded forms. It does not identify a physical unit.

Exercise exact normalization, reflection and synthetic one-sided
prediction, independent tallying and a full invented projection
through the actual layout loader. Expected under one minute per
phase, with 180 s, 512 MiB, 16 MiB final and 4 MiB progress caps.
No raw, previous result payloads, images, protected, outside
material or retry. Preserve original failure and retire passes.
