_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2009 — Abbreviation expansion shifts the two-spelling diagnostic

## In plain language

A prior Voynich result found too many similar spellings in
IT for a model in which each shared preference can produce
at most two forms. We applied the same limit to a readable
medieval work. Its edition preserves abbreviations in one
version and expands them in the other. Neither version
exceeded the limit under the registered test. Expansion
lowered the measured excess, even though the same word
positions were scored. The diagnostic can therefore move
when an edition changes how a spelling is written. The
test gives no estimate of how often the model works in
other known texts.

## Evidence

All 119 scored page events and 173,528 cross-role word-pair
opportunities exactly match E1989. At 7,783 eligible positions
the word changes under expansion. Both forms use the same
admitted lines, positions and historical folds. Their factored
width and spelling probabilities are learned separately, with
the held page fold excluded. The same favorable independent
two-spelling-state bound used in E1997 is applied to each
packed role law. Rates are per thousand cross-role pairs,
with historical page events weighted equally.

| Reading | Near lift minus exact lift | Optimistic cap | Excess [95% page range] |
|---|---:|---:|---:|
| Abbreviations preserved | −.37806 | .00000 | −.37806 [−1.90668,+1.08080] |
| Abbreviations expanded | −3.42804 | .00069 | −3.42873 [−5.17613,−1.69703] |
| Paired expanded minus preserved excess | — | — | −3.05067 [−4.32749,−1.75110] |

The registered decisions are NO_EXCLUSION and
EXPANSION_DECREASE. The paired deletion range
[−3.19842,−2.84375] clears the practical margin of one.
The expanded reading has clear slack for this necessary
inequality. The abbreviated interval crosses zero and
reaches above one, so a modest obstruction remains
uncertain there. No actual two-spelling process was
fit or verified. In contrast, E1997's IT manuscript
excess is +10.564 [5.833,15.133], with ZL open. The two
studies differ in text, role and editorial population.
They do not constitute a matched cross-corpus or
language comparison.

## Verification and next decision

The integer sums with independent neighbor enumeration
and explicit cross-line counting agree exactly. Output-only
verification checked the original geometry, all 173,528
pair opportunities, exact cap and residual arithmetic and
both receipts. The two native passes took 628.92 and
645.12 seconds. The qualification projected a shorter
runtime from invented records, so the actual duration
exceeded the estimate while remaining within its 900-second
cap. Peaks stayed below 248 MiB. One earlier tiny invented
fixture omitted zero-mass word keys and was corrected
before source access, with the failure preserved.

under `1bab8cf0b46f9e7b70c2c81dc3fc40771ed0c31a`. The
edition is Karl Gunnar Johansson, Menota, version 0.9.9,
CC BY-SA 4.0. No Voynich, protected, image, raw edition,
external or old result body access. E1993's stopped
orientation study remains unchanged. No retry or
additional input verification.

Next keep the manuscript's original roles, probabilities
and typed-word equality fixed, and change only the
definition of one edit to use E008's reversible canonical
sign units. This directly measures how much the existing
IT obstruction depends on counting typed characters.
No intermediate breakthrough or decipherment is established.

[Protocol](../experiments/E2009_HISTORICAL_TWO_SPELLING_CAPACITY_PROTOCOL.md) |
Closure
