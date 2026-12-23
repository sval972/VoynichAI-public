# E2130 — Directed sign choice favors the recorded order inside words

## In plain language

We made an alternate version of each eligible word
by reversing a stretch that starts and ends with
the same sign. Both versions keep the same outward
signs, the same sign counts and the same neighboring
pairs if direction is ignored. A reversible local
model gives that closed path and its reversal
the same weight. We gave both predictors the same
fitted preferences for individual sign positions.

The predictor that uses the direction of sign pairs
assigned more probability to the recorded spelling
in both transcriptions. The gain held when neither
candidate was in the fitting vocabulary. A second
sign of history provided further gains on that
unfamiliar set. The test supplies evidence about
how signs are arranged under these conditions.

The next step tests whether documented multi-sign
fragments could account for the literal direction
even if transitions between the fragments are
reversible. That will distinguish two ways of
getting the effect on exactly the same spellings.

## Frozen evidence

**DIRECTED_SIGN_PATH_GAIN.** Both strict witnesses
clear the full support rule, with 356 ZL choices
in 39 groups and 861 IT choices in 43 groups.
The two candidates preserve both outer pairs,
paths outside the selected span and complete
undirected adjacency. The positive matched-stock
results cover 202 and 548 choices. When neither
candidate is fitting-known, 166 and 385 choices
remain in 30 and 41 groups.

| Full contrast in bits per assignment | ZL [paired range] | IT [paired range] |
| --- | ---: | ---: |
| DIRECTION_OVER_POSITION | 0.55222 [0.30911, 0.80474] POSITIVE | 0.61083 [0.46880, 0.75892] POSITIVE |
| DIRECTION_PLUS_POSITION_OVER_FAIR | 0.34890 [0.10681, 0.55818] POSITIVE | 0.49738 [0.36224, 0.61716] POSITIVE |
| ONE_OVER_FAIR | 0.45508 [0.26189, 0.61554] POSITIVE | 0.47769 [0.28714, 0.62324] POSITIVE |
| POSITION_OVER_FAIR | -0.20332 [-0.42282, 0.00940] OPEN | -0.11345 [-0.23622, 0.00760] OPEN |
| LONGER_OVER_ONE | 0.32766 [0.05964, 0.58733] POSITIVE | 0.31614 [0.18813, 0.44900] POSITIVE |

All deletions for the primary gain are above .02
in both views, [.48793, .59630] and [.58746, .65424].
POSITION_ONE picks the recorded orientation at
76.57% and 77.94% equal-group accuracy. POSITION_TWO
reaches 92.35% and 96.98%. Position-only accuracy
is 55.25% and 59.59%, with log-score comparisons
against FAIR still open. The tests concern the
paired log scores.

| Companion | ZL direction gain | IT direction gain |
| --- | ---: | ---: |
| MATCHED_STOCK | 0.59020 [0.34782, 0.85036] POSITIVE | 0.59732 [0.42092, 0.77560] POSITIVE |
| UNFAMILIAR | 0.77975 [0.47376, 1.07341] POSITIVE | 0.86938 [0.64941, 1.08624] POSITIVE |

Longer versus one-sign plus position improves the
unfamiliar score by .19910 and .17089 bits.
ZL matched-stock longer gain is open, while IT
is positive. The primary only adds first-order
direction to fixed position preferences. More
flexible positions or a different underlying
unit representation could produce directional
literal spellings. The related transcriptions
and fixed-score group ranges do not provide a
new independent confirmation. No meaning,
language or certified intermediate breakthrough.

## Verification and closure

Exact same-path involution and adjacency checks
agree with independent full stopped-word and
local closed-path odds. Verified same physical
folds, all censors, fitting-stock membership,
candidate support, receipts and group summaries.
Producer 4.652 s, auditor 3.947 s, 75,945 encoded
bytes, maximum difference 1.066e−14. Both full
invented executions and 84 regressions pass.
Both exact strict E008 passes close. No other
corpus, raw, image, protected or external input.

[Protocol](../experiments/E2130_CLOSED_SIGN_PATH_DIRECTION_PROTOCOL.md) |
Closure |
[Portfolio review](RESEARCH_REVIEW_20261117_TYPES_OPTIONAL_AND_DIRECTION.md)
