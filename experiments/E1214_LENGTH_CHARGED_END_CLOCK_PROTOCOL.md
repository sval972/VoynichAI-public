# E1214 — Do the word-end factors improve complete-word prediction?

Cycle 29 block 4. Freeze before any new input pass.

E1213's end clock predicts the same interior glyphs better than its onset
clock when both use known word length. E1204/E1205 assessed the earlier
position law with hidden spaces or counts. E1182 compared stopping rules.
None of these compares a fixed end-conditioned spelling factor with the
exact conditional prediction of the strongest existing generative spelling
law given the same word length. An onset-dependent stochastic stopping rule
can itself produce a predictive end effect after conditioning on length.
Test if the fixed end factors supply information beyond that consequence.

## Complete word laws

Supply the first word and the number of tail words. Retain observed word
boundaries as the spelling outcomes. Charge each word's entire spelling
and length. Let BASE be E1205 AGE_SEP with its original off-fold stopping
law. BASE defines a proper length distribution for every preceding final
glyph. Factor BASE exactly into its length probability and its conditional
next-glyph probabilities given that length, the paid prefix and left
context. Compute the conditional factors by summing over future glyphs
and stopping at the given length, without using future glyph identities.

START and END draw the length from that same BASE distribution and retain
the BASE conditional factors except at E1213's fixed differing-clock
targets. At those targets replace the next-glyph factor with the frozen
E1213 START or END table. All factors are normalized. Score a replacement
model by adding the log ratio of each replacement to the BASE conditional
factor to the original complete-word log probability. This charges the
common length law without a new length fit. Neither replacement may
alter word-count support, select positions after scoring, or change the
already paid previous glyph. Count itself is supplied and is outside
this comparison.

For fixed length L and age i, define the continuation mass from address
(a,b) as the sum over c of the probability of emitting c and then either
stopping if i=L or continuing into the next address (b,c). The conditional
next-glyph probability is its c summand divided by the continuation
mass. The product of the conditional factors and the initial length mass
reconstructs BASE exactly. Verify this telescoping identity on small
enumerations and on the changed-length words. Use stable arithmetic and
preserve the same forced-stop cap. Audit with a separately expressed
backward contraction and direct reconstruction.

## Outcome and scope

Primary END over BASE must exceed .005 bits per all tail glyphs with a
positive lower paired bound in both views. Otherwise MISSED. Use equal
physical groups, 2,000 paired draws and seeds 1214000/1. Retain START over
BASE and END over START as diagnostics. END over START must recover the
existing E1213 signed effect exactly within numeric tolerance, since the
length charge and all other spelling factors cancel. Its previous
all-tail estimates are .004559 ZL and .004992 IT. This is a consistency
check and does not count as new evidence. No claim of historical
length planning, semantics, or free-generation adequacy follows.

Use one pass per phase per exact E1165 TRAIN frame and respective E1193,
E1198, and E1213 numeric output. Preserve E1182 admission, grouped units,
physical folds, f2/f7 exclusions and all 2,137 lines. No raw or protected
source, image, external stock, or newly fitted parameter. Before the final
freeze, run exact frame history checks and reconcile the numeric archive
identities with their completed receipts. Reuse the archived sufficient
statistics to reconstruct fixed tables. Verify old BASE score, event
identities, cohort and fixed comparison contributions. Check full-word
normalization on a finite fixture, ratio and common-factor cancellation,
no target leakage, and end-state handling. Forecast under one minute per
phase and 16 MiB output, caps 600 seconds and 128 MiB. Preserve partials
and retire unused passes on failure. This protocol draft opens no input.
