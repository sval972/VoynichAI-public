# E2014 — Spelling contrasts among distinct lines

## Source and held inputs

Use the strict derived E008 TRAIN stream with SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The literal history query returned UNKNOWN_IN_INDEX_COVERAGE. E008 and the
authored E1755, E1984, E1986, E1987, E2000, E2010 and E2013 records establish
reuse and relevant interpretations. One producer and one auditor for this
new contrast. No old result body, raw source, protected text, manuscript
image, or outside source. Keep witnesses separate and prior scopes closed.

Use E2010's original line positions, page parity division, familiar
vocabulary fit on other physical folds and full opposite-parity familiar
donors. Unknown target word width stays unknown to each assigned word law.
For each scored part reconstitute the role profiles using the full donor
input and the original smoothing. Pack the complete role distributions
to Q=10^12 as in E2009. There are no edit relations in this experiment.
A line enters if it retains its actual first and last slot and at least
one interior slot, all familiar in the held fit. Retain line/role indexes
from the original transcription. Average across every familiar interior
word in that line. No filtering by line length or observed equality.
The model conditions on the retained geometry and lexical eligibility.

## Competing predictions

Let A be the line average of one-hot interior observations minus the
assigned interior probability vector. Let B be the average of the two
one-hot edge observations after subtracting their respective probabilities.
The line contrast U=A-B enters the inner product with each distinct
eligible line in the same part. If lines are conditionally independent
given a shared state and the donor input, and the conditional mean word
vector is stationary by role, then all lines have the same conditional
mean U. Their expected product is the expectation of its squared norm
and is nonnegative for any number of possible spellings, with arbitrary
role-specific shifts and asymmetric states. The constraint is still
nonnegative under any fixed common centering, including the packed
profiles. A role-common additive shift relative to the assigned packed
profiles gives zero. This zero constraint depends on the assigned
centering. Direct dependence between lines or varying conditional means
by line are alternatives. A concrete example for two lines is opposite
responses to the same state, whose inner product is strictly negative
when the responses differ from zero.

Observe one within-part cross-line endpoint per witness, scaled per 1,000.
Report the numeric split into interior/interior minus both mixed terms
plus edge/edge on those exact same pairs. Disallow inference from individual
components. Weight each group's parts by the number of eligible line
pairs and compare at equal physical group weight. Require 250 pairs
and 20 physical groups per witness, without choosing support by
observed values. Original native frame anchors are 183 page records,
252 parity parts and familiar slot counts 3,732 and 11,104 (ZL and IT).
The number making the stricter complete-line gate is assessed once.

Use 2,000 whole-group resamples and all group deletions. Seeds 2014000,
2014100 for the two witnesses, respectively. Direction requires mean
and delete-group endpoints beyond 1 per 1,000 and the interval on the
same side of zero. Equivalence requires all quantities strictly within
the margin. Otherwise the witness stays OPEN, or UNASSESSABLE on low
support. Report each witness on its own. Joint outcomes distinguish
exclusion of any tested stationary independent-line state in both or a
single witness, positive-only exclusion of the exact common shift in
both or a single witness, equivalence in both, OPEN, and UNASSESSABLE.
A zero or open outcome does not establish model adequacy. A positive
result leaves role-specific sharing and fit error possible. A negative
result excludes the stated stationary independent-line condition and
permits line-specific response or line dependence. No estimate of
language, physical units or meaning follows.

## Exact calculation and stopping

At the part level use an even common denominator D, the LCM of 2 and
the eligible interior counts. Multiply observed and model vectors by
QD. Accumulate sparse within and mixed products and exact dense law
dot products. Verify the grouped identity by independent sums over
distinct pairs of lines. Preserve numerators, D, counts, exact group
rates, identity and geometry hashes without candidate word strings.
Use strict source payload parsing and immutable receipts under the
reused native wrapper. Test positive, zero, negative, differing interior
counts, exact centering, complete role gates, decision boundaries, and
two invented full-size pipeline passes. Each actual phase is capped at
600 seconds, 512 MiB peak and 4 MiB decoded output, with at most 1 MiB
in flushed checkpoints. One producer followed by one auditor. Preserve
original failures and partials, retire unused passes on failure, and
verify only the newly produced result and receipts.
