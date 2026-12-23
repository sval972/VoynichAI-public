# E2159. Distinct same-shape spellings at four lags of one anchor

## Opposing predictions

Let u be the anchor and Q the fixed fresh-word
law for this role. A hit means another word has
the same shape S(u) and a different literal
spelling. Let β be the fresh probability of
such a hit. The target word is withheld.

Under exact retention, each step retains the
previous complete word or draws a new one from
Q. With cumulative retention g(d), the hit
probability is `β × (1 − g(d))`. It cannot
decrease with lag.

Under shape retention, each step retains the
previous shape or draws a new one from its fresh
distribution. After either choice, redraw the
spelling from Q given that shape. The hit
probability is `β + η × g(d)`. Here η is the
fresh probability of drawing a different shape
multiplied by the chance of drawing a spelling
different from u within its shape. It is nonnegative.
The hit probability cannot increase with lag.

Both predictions permit arbitrary fixed Q and
nonnegative per-step retention rates, with g(d)
the product of those rates. Mixture weights can
differ by anchor and its prior context but must
stay common to all four predictions for that
anchor. Future words cannot choose a rate or base
law. Exact retention and shape retention both
predict a nonnegative decay in their own excess
equality rates. Removing exact repeats to form
the distinct-spelling event separates their
predictions. Hybrids and other context-dependent
laws may yield either sign.

## Original strict data and common anchor support

Use one producer and one auditor pass on strict
E008 `results/E008/v1/converted_loci.jsonl.gz`,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Preserve the two witness views and original
5,000/12,676 noninitial word slots on literal
page and original role tapes. At every anchor
with four subsequent words of that role on the
same recorded page, score the four targets for
that one anchor. No source or shape outcome can
change the selected four positions. Preserve
every eligible anchor and its exact history depth.
Model assumptions concern recorded sequence,
without asserting physical composition order.

Literal source history
and authored E2080, E2092, E2096, E2097, E2101,
E2103, E2154 and E2158 establish prior uses and
exact closed scopes. No prior numeric result,
raw source, protected material, image,
historical or outside source enters the test.

## Primary and companions

Primary JOINT_SHAPE is typed width, initial q and
final y together. WIDTH and MARKERS retain those
two narrower definitions separately. SAME_LINE
uses the same joint shape and requires all five
positions on the same retained source line.
Count complete equality, shape equality and shape
equality with distinct spelling at every lag.
Exact equality implies every selected shape
equality. Verify this partition per anchor and
aggregate. Keep all zeros and actual lag hit
counts, with no smoothing or fitted law.

For each group the primary contrast is the
lag-one distinct-hit rate minus the mean of
lags two through four. Exact retention predicts
a nonpositive value, and shape retention a
nonnegative value. Report identical signed
comparisons for exact and total shape agreement,
with separate adjacent lag changes as descriptive
diagnostics. The companion results do not change
the primary decision.

Full panels require 1,000 anchors in 20 groups,
including at least 80 anchors whose distinct-hit
indicator varies across lags in at least 12 groups.
SAME_LINE requires 500 anchors in 15 groups and
50 variable anchors in 10 groups. Use equal physical
group rates, 2,000 paired group resamples and .003
point, equivalence and every-deletion rules. Seeds
2159000 plus 1,000 per view, 100 per panel and
indices 0, 1, 2 for distinct, exact and all shape.
Both primary directions positive yields
SHAPE_DIRECTION, both negative yields
EXACT_DIRECTION, both equivalent yields
PRACTICAL_EQUIVALENCE. Otherwise distinguish
OPEN_OR_MIXED and UNASSESSABLE. Even a supported
sign leaves actual implementation, causal
identity, language and meaning unresolved.

## Execution

Use rational finite laws with nonconstant rates
and planted opposite signs, exact nested event
accounting, full owned positive and negative
paths, independent enumeration and output checks.
Run 84 targeted regressions. Local CPU, 240
seconds and 768 MiB per phase, 8 MiB encoded
result and 1 MiB progress. Expected seconds per
phase with each group checkpointed. Retain
original failures, retire unused phases after
an actual failure and close both exact passes.
No native rerun or backfill.
