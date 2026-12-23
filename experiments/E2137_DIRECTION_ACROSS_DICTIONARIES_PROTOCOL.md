# E2137 — Direction across two equally sized fragment dictionaries

## Factorial comparison

Use exactly the E2136 strict E008 noninitial words, original roles
and five physical folds. Fit both dictionaries on the other four
folds. One has the original documented fragment spellings; the
other selects the most frequent fitting substrings with identical
counts of types of each length. Both use exactly the same
shortest-split and lexical tie rule. Require the original minimum
of five replaced types per view and fold before held scores.

For each dictionary separately, fit the E2133 original cyclic
directed and stationary reversible continuation laws with two
preceding groups. They share training paths, wrap windows, prior,
first emitted fragment, the probability row after one fragment,
and every history-specific stop probability. The only change
within each pair is symmetrizing the stationary triplet flow.
FREQ_DIR and FREQ_REV are the frequency fits. DOC_DIR and DOC_REV
are the documented fits. Keep each dictionary's original
noncyclic two-group law, FREQ_ORIGINAL and DOC_ORIGINAL, and the
common CAL_CLOCK. The shared boundary law within a pair can be
asymmetric. The reversal constraint concerns continuation given
two fragments, before these boundary terms. Record the fraction
of cyclic fitting windows that cross the word end.

All models predict complete typed words by summing over every
compatible group path. Every view, role and fit shares the exact
E2090 word-width and vocabulary-familiarity probability budget.
The target width, familiarity, fragment count and parse are not
supplied. Under the fixed fitting procedures the documented list
replays the E2133 directional comparison, because E2136's
shortest document split matched every recorded fit split.
Check published E2133/E2136 replay points without reading their
prior result payloads. Keep the original common novelty and
exact repeat checks. Keep the raw/budget difference for FREQ.

## Decisions and inference

The two within-dictionary directional contrasts are the primary
evidence on full and realized unfamiliar spellings of both views.
A supported direction requires directed minus reversible and
directed above CAL_CLOCK moving positively in all four cells
for that dictionary. Support in both dictionaries selects
DIRECTION_SUPPORTED_ACROSS_DICTIONARIES. Report the paired
interaction (DOC_DIR−DOC_REV)−(FREQ_DIR−FREQ_REV) on each of the
same four cells. The interaction measures the size difference.
It does not have to vanish for direction to survive both.

A documented-only result requires supported documented direction,
equivalent or negative frequency direction in all four cells,
frequency reversible above CAL_CLOCK in all four, and positive
interaction in all four. The opposite mirror conditions select
frequency-only, with negative interaction. Otherwise preserve
open/mixed, ordinary support or dictionary-separation failures.
The noncyclic and absolute adequacy comparisons remain separate.
No narrow result certifies the historical grouping.

Keep original E2136 support and E2132 margins. Equal physical
group effects, 2,000 fixed-fit paired draws, every group deletion,
seed 2137000 plus 1000 per view, 100 per panel and metric index.
Full invented phases, exhaustive substring/parse and stationary
reversal checks, positive/negative/equivalent verdict controls,
output-only number audit and 84 regressions. Two new exact
strict E008 TRAIN phases under one frozen commit. Cap 240 seconds
and 768 MiB per phase, with 1 MiB fit checkpoints and 12 MiB
decoded output. Expected combined CPU under two minutes and
stored output less than 25 MB. Preserve original partials and
retire unused passes on a native error. No protected, raw, images,
outside input or old result payload.
