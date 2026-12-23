# E1829 — Can a reversible sign map predict held line-final words?

## Decision and exact source

Use the [six-block review](../reports/RESEARCH_REVIEW_20261108_LEXICAL_CONTEXT_AND_POSITIONAL_CODE.md).
E1827–28 test invariants and miss joint support. A
position-specific role map can alter repeats inside one
word, so the E1828 invariant alone cannot test its
predictive adequacy. Here fit the map from other groups
and give a conditional forecast on the held groups.
E1509 scores swaps of two body words and E1392 scores
Currier-specific within-word patterns. Neither fits
a reversible role map. This comparison uses a final
and an interior word at the same two widths.

Use one exact E008 derived TRAIN pass per phase. Known
SHA history UNKNOWN within coverage, manually reconciled
with E008, E1697, E1756, E1784 and E1821–28. Preserve
closed scopes. Separate strict readings and their observed
EVA/STA1 word tuples. No protected, raw, images, outside
access or native retry.

## Information and rival laws

For each line with a final word of both widths at least
three and at least one eligible equal-width interior word,
select one interior by a fixed hash of literal line and
slot identities. Exclude the first and second words.
Selection uses no spelling beyond the supplied widths.
The two distinct word slots are the unit of evaluation.
The query gives the two words, both widths, and the fact
one was final. It does not give their orientation. Both
training roles have exactly one word per selected line.

For each physical fold and unit definition, derive the
alphabet from all noninitial strict words in the other
folds. Reserve a fixed unseen bucket, which the reversible
map leaves unchanged. For each pair of exact widths and
each index, estimate two distributions on this alphabet.
SEPARATE uses each role's counts plus one per symbol.
RECODE sorts the two known-sign count vectors from most
to least frequent, with literal symbol ties, then maps
corresponding ranks. Pool the mapped counts plus two per
symbol and unmap for the final role. A missing cell yields
uniform probabilities in both arms. This alignment
maximizes the pooled independent-position likelihood over
bijections for the fixed role counts. It can miss a more
contextual or word-conditioned mapping. BLIND gives
equal odds to both assignments.

For the two possible assignments compute the product of
the corresponding role position probabilities. Normalize
across the two assignments. Give .5 to each assignment
when their visible tuples are identical, and retain them
in the denominator. This is a proper score for the
binary conditional orientation. The two words and
both widths remain supplied. Fitting uses only other
groups. Keep the individual coverage and fold receipts.

## Decision, qualification and budget

Require 20 groups, 150 line pairs, 120 distinct pairs and
25 pairs with different RECODE and SEPARATE odds in each
panel. A preferred law must beat BLIND and the other law
by .015 bits per line pair, equal group weights, in full
and every group deletion, with both lower endpoints of
2,000 group draws above zero. Fixed seeds 1829000–1829015
by view, map and ordered contrast. Require mean top-choice
confidence minus observed top-choice success within ±.10
for the preferred law in full and all deletions. Ties
have half success. Report all score and calibration gaps
and require the same preferred law in both views and
units. If neither passes, report unresolved. If support
fails, report unassessable. No historical key, full word
generation, language or meaning follows.

Qualify exhaustive small-alphabet likelihood maxima,
same-budget normalization, unseen bucket, swap invariance,
known positional map and both full invented phases. Use
local CPU, expected under one minute per phase, hard
180 seconds and 512 MiB, fold checkpoints and under
16 MiB uncompressed results.
