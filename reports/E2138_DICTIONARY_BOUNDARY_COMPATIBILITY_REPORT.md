# E2138 — The documented vocabulary preserves the complete recorded word masks

## In plain language

The documented fragments and the equally sized list of frequent
substrings both make useful whole-word predictions. We removed the
recorded spaces from each eligible noninitial line tail. Then we
checked whether either dictionary could cover the resulting string
with as few fragments as possible while still keeping every real
word division.

The documented dictionary kept all the recorded divisions. The
frequency dictionary ruled out the recorded full split in 49
lines across the two transcriptions. The frequency rule also
ruled out more positions overall. Too few lines had the same
number of positions ruled out by both rules to determine how
much of the difference comes from that extra pruning. The
disagreement measures a second property beyond spelling scores.

Next test a dictionary that learns from whether a fragment
occurs inside words or across training spaces. That can test
whether training boundary placement accounts for the documented
dictionary's joint spelling and boundary skill. Both current
dictionaries learned from transcribed words, and the two
transcriptions share a manuscript. No physical grouping,
language or intermediate breakthrough is established.

## Frozen evidence

**DOCUMENTED_BOUNDARY_CONSTRAINT_SURVIVES**, exact in both
strict transcriptions. The group-average FREQ minus DOC full-mask
incompatibility is +2.606 percentage points [0.517, 5.526] in
ZL and +3.104 [1.654, 4.687] in IT. All deletion ranges remain
above one point, [1.478, 2.668] and [2.720, 3.174].
The observed pooled counts below differ from the equal-weight
group rates. All E2122 target lines and real cut counts replay.

| Exact cohort and outcome | ZL | IT |
| --- | ---: | ---: |
| Full tails with gaps | 682 | 1,575 |
| Physical groups | 43 | 45 |
| Real gaps | 4,318 | 11,101 |
| Possible gaps | 25,141 | 62,216 |
| Documented rejected possible gaps | 4,854 | 12,008 |
| Frequency rejected possible gaps | 7,805 | 20,990 |
| Documented incompatible full masks | 0 | 0 |
| Frequency incompatible full masks | 6 | 43 |
| Frequency individually rejected real gaps | 6 | 45 |
| Extra fragments to force all recorded cuts, frequency | 6 | 56 |

There are no joint-only failures. Equal pruning yields just
36 and 74 tails in 24 and 31 groups. This companion misses
the 100-tail floor in both views. The corresponding frequency
mask counts are zero and one. No matched effect is inferred.
The registers retain every line and both exact cut masks.
DOC rejected about 19.3% of possible positions in each view,
while FREQ rejected 31.0% and 33.7%.

Both inventories use the exact E2136 span-width capacities and
all-role fitting data. The earlier E2122 word-mask readout used
only interior fitting words. The current documented counts
differ slightly for total pruning and still give exact mask
retention throughout. The score and exact constraint matter
jointly for a spelling proposal, but they use adaptive TRAIN
with correlated witnesses and fixed-fit group resampling.

## Verification

Independent shortest paths, same-pruning opposite examples,
joint-only failures, receipt and exact row audits, both
full invented routes and 84 regressions pass. Both native
results have identical bytes. Producer 3.641 s, auditor 3.057 s,
756,410 decoded bytes. Both exact strict E008 passes are
consumed and closed. No protected, outside, raw, image or
older result payload used.

[Protocol](../experiments/E2138_DICTIONARY_BOUNDARY_COMPATIBILITY_PROTOCOL.md) |
Closure
