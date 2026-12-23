# E1396 — Do both neighbors of a repeated word recur together?

Cycle 65 block 1. Freeze before derived TRAIN passes.

## Bounded decision

1. Select joint recurrence around an identical middle word on different lines.
   An exchangeable right-flank assignment can preserve strong one-sided
   word associations. Recurring three-word templates can add joint recurrence
   beyond those separate frequencies. An avoidance rule can reduce it.
2. Park another fragment-distance comparison after E1394/E1395. It would not
   measure joint recurrence of two complete neighbors.
3. Park a new inscription identification without independent role evidence.

E1173 measures two-word recurrence under supplied local composition. E1264
tests off-fold adjacent pair attestation at fixed line inventory. E1348 tests
repeat counts within a line. This comparison supplies the identical middle
word, separate left and right spelling frequencies, lengths and line roles,
and asks whether complete neighbors co-recur across lines. No causal claim
follows from residual joint recurrence.

## Frozen data and reference

Use exact E1165 strict literal EVA TRAIN frames. Take all consecutive triples
on each line, with no bridge. Group by physical group, exact middle spelling,
exact left and right lengths, whether the left word is first and whether the
right word is last. If several triples in a cell are on one line, retain the
earliest middle position for scoring and log the omitted indices. This fixes
one occurrence per line without using flank spelling to choose it.

For each cell with n retained occurrences, let M=choose(n,2). Let L and R be
the counts of unordered pairs agreeing in left and right spelling separately,
and J the count agreeing on both. Uniformly permuting right spellings across
the fixed positions leaves L and R invariant. Each original left-agreeing pair
then has chance R/M of also agreeing on the right. Expected J is L times R
divided by M. Define an informative cell by 0<L<M and 0<R<M. Keep deterministic
and singleton cells with their identities, outside the primary denominator.

Require at least 12 informative cells, ten physical groups, 60 informative
occurrence pairs and three expected joint matches per witness before comparing
effects. On failure report support only. Calculate observed minus expected
per 1,000 informative pairs, averaging within group first and then across
groups equally. Use 2,000 paired group resamples, seeds 1396000/1. Joint excess
requires both means >5 and both lower bounds >0. Mirror for deficit. Small
residual requires both entire ranges within [-5,5]. Otherwise unresolved.
Preserve pooled counts as diagnostics. Lines and groups are still related, and
additional shared context can explain departures from flank exchangeability.

## Scope and verification

One pass on each exact E1165 TRAIN frame per phase, four total. Producer uses
multiset collision formulas. Auditor directly enumerates unordered occurrence
pairs and verifies the earliest-per-line selection independently. Qualify the
expectation by exhaustive labeled permutations with duplicates, deterministic
cells and repeated same-line anchors. Retain numeric cells and identities with
no spellings. Cap phases at 90 seconds and 4 MiB per decoded input/output.
Preserve original partials and retire unused passes after failure. No raw,
protected, images, external material, generation or old verifier access.
