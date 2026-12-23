# E1343 — Does the prior ending favor reuse of a word in the same context?

4 November 2026. Cycle 54 block 3. Freeze before new derived TRAIN passes.

## Predictions

A fixed local reuse rule can draw from any earlier occurrence of the
right shape. A context-selective rule favors a prior occurrence whose
preceding word had the same ending class as the recipient's preceding
word. Test terminal y versus other, motivated by the established
boundary association. The first glyph of the recipient is supplied, so
the test cannot earn a gain merely by better predicting that glyph.
E1282 and E1283 weight donors by frequency and age. E1336 compared a
pool with one recent donor. E1176 tested lexical succession without a
local donor pool. E1342 tested the second glyph without word reuse.
The contrast here is the assignment of reuse mass within the same
pool, over the full recipient tail.

## Frozen test

Use both E1165 derived TRAIN frames and E1342's grouped glyph and
line-admission rules. Score from the second word, use only prior
noninitial word occurrences on the same line, and tag each by the
literal grouped terminal y of its predecessor. An occurrence is
eligible if its grouped length and first glyph equal the supplied
target's. Condition on the actual immediately previous word,
target first glyph and length. Only suffixes are predicted.

BASE is a common normalized one-glyph transition law fitted separately
by reading, excluding the target group fold. Each transition after
the supplied first glyph knows its previous glyph, length capped at
three, whether it is the first or last transition, and the preceding
word's terminal-y flag. Fixed half-count smoothing uses the entire
qualified E1272 grouped alphabet. Multiplying the transition factors
gives a normalized full-suffix probability at the supplied length.

POOL, SAME and OPPOSITE each assign a fixed 1/128 of total mass to
the eligible occurrences if the pool is nonempty. Weights are 1 for
POOL. SAME gives weight 2 to context-matched occurrences and 1 to
the others. OPPOSITE reverses those weights. Each reweights the same
eligible occurrences, preserving duplicates. Normalize donor weights
before adding the BASE mass. No pool falls back to BASE.

The primary population is every target where the three normalized
donor distributions can differ. This is decided before seeing the
suffix, from the donor inventory and target shape. Retain all eligible
opportunities and first/length source indices as a numeric disposition
ledger, and score every primary target even when its suffix has never
occurred before. Require 100 primary targets and 15 physical groups
per reading before estimating any effect. Report total eligible targets,
nonempty pools, primary targets and observed hits. All gains use the
equal-group average of group mean log-score differences in bits per
primary target. Resample groups 2,000 times, seeds 1343000/1343001,
using paired indices across contrasts.

Support for selective reuse requires SAME minus POOL and SAME minus
OPPOSITE means both >.005 with positive lower bounds in both readings.
If OPPOSITE wins both analogous comparisons, the tested direction is
constrained. If both SAME minus POOL intervals lie inside ±.005, the
SAME advantage is within margin. Otherwise unresolved. Report
SAME minus BASE and POOL minus BASE as secondary context. A positive
test concerns these fixed weights and a specific predictive feature.
It would establish no particular historical copying operation.

## Verification and closure

Two literal SHA lookups returned unknown within coverage. Reconciled
via E1165, E1272, E1342 and prior exact closures. One new pass per
derived TRAIN frame per phase. No source expansion, raw, protected
or image material. Verify prefix-only donor selection, exact mass
conservation, list and tuple glyph sequences, fold exclusion and
paired scoring. Local CPU, forecast under 30 seconds per phase, caps
300 seconds and 16 MiB. Preserve original failures and retire
unused passes. No alternate weights, strata or threshold rescue.
