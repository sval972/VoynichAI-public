# E2136 — Documented fragments beat the frequency dictionary in one transcription

## In plain language

We compared two equally large lists of sign fragments. One list
uses the documented fragment spellings. The other picks the most
frequent pieces of each length from the fitting words, with the
same number of pieces at every length. Both use the same rule for
finding the shortest split during fitting. That rule reproduced
every documented split when given the documented pieces.

The frequency-based dictionary needed fewer fragments to spell the
same fitting words. On the held training folds, both dictionaries
beat the common reference. The documented pieces predicted full and
unfamiliar words better in ZL. The same comparison stayed open in IT.
Word length and familiarity probabilities were identical, so the
difference reflects how the laws rank possible spellings. All
models still predicted too few exact repeats.

The next test will compare reversible and directed fragment
transitions in both dictionaries. That will test whether the earlier
direction result depends on the documented fragments. The current
comparison gives no historical reading or certified breakthrough.

## Registered results

**OPEN_OR_MIXED.** The joint dictionary advantage misses because
both IT primary comparisons remain open. Equal-physical-group bits
per word and paired fixed-fit ranges. Supports are 5,000/12,676
full and 1,300/2,557 unfamiliar, across 43/45 groups.

| Comparison | ZL strict | IT strict |
| --- | --- | --- |
| Full documented over frequency | +0.094 [0.025, 0.159], positive | +0.018 [-0.036, 0.074], open |
| Unfamiliar documented over frequency | +0.280 [0.123, 0.429], positive | -0.015 [-0.240, 0.169], open |
| Familiar documented over frequency | +0.008 [-0.049, 0.064], open | +0.030 [0.008, 0.052], positive |
| Full documented over CAL_CLOCK | +0.605 [0.496, 0.708], positive | +0.433 [0.335, 0.533], positive |
| Full frequency over CAL_CLOCK | +0.510 [0.402, 0.610], positive | +0.415 [0.319, 0.518], positive |
| Unfamiliar documented over CAL_CLOCK | +1.028 [0.799, 1.252], positive | +1.044 [0.788, 1.295], positive |
| Unfamiliar frequency over CAL_CLOCK | +0.747 [0.510, 0.978], positive | +1.060 [0.842, 1.286], positive |
| Full documented minimum over typed two | +0.096 [0.034, 0.155], positive | +0.029 [-0.015, 0.069], open |
| Full frequency minimum over typed two | +0.001 [-0.076, 0.081], open | +0.011 [-0.036, 0.057], open |

The dictionary swaps replace 13–14 documented types in ZL and
19–21 in IT, with every width's type count preserved. The exact
shortest-split and lexical tie rule reproduces all 20,000 ZL and
50,704 IT fold-indexed original documented paths. Its resulting
predictions equal the original canonical law on all held rows.
This is a reproducible property of these documented vocabularies
and fitting words, with no inference about uniqueness of all
minimum-length paths or the writer's units.

Across the same fitting slots the documented and frequency
dictionaries use 83,872 and 68,812 fragments in ZL. In IT they
use 207,108 and 164,331, respectively. Frequency needs 18.0%
and 20.7% fewer fragments. The raw unfamiliar documented advantage
is open in both views. Equalizing the budget removes an adverse
unknown-allocation component of −.18316/−.10331 bits and produces
the ZL unfamiliar advantage above. Common novelty calibration
passes both views. Same-role repeat residuals for the two main
models are about 1.425–1.428 points in ZL and 1.019–1.020 in IT,
beyond the .5-point criterion. Both views use previously explored
TRAIN, with shared manuscript origin and fixed-fit uncertainty.

## Verification

Independent substring counts, exhaustive owned shortest-path
enumeration, original E2133 score replay, both full invented
phases, file/role audits and 84 regressions passed. Native
producer 29.660 s, auditor 32.677 s, 6,392,679 decoded bytes,
maximum numerical difference 3.375e-14. Both exact strict
E008 phases consumed and closed. No protected, historical
result payload, raw, image or outside data used.

[Protocol](../experiments/E2136_WIDTH_MATCHED_DICTIONARY_PROTOCOL.md) |
Closure
