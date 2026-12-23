_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E694: faster exact word-division counting, with unchanged search results

## Plain-language explanation

**Question.** Can we avoid repeatedly scanning a large vocabulary when counting
the ways to divide a candidate reading into words?

**Approach.** Look up only suffixes whose lengths occur in the vocabulary,
while preserving the old method's count and chosen example word divisions.
Keep the key search unchanged. Compare every result with the frozen E692
outputs and an independent exhaustive checker before the larger source test.

**Findings.** All 1,024 base questions, their 1,024 alternate gap annotations
and eleven fixed examples produce exactly identical result objects, including
keys, strings, word-division witnesses, search counters and capped frontiers.
Large artificial dictionaries also give identical exact integer counts.

**Significance.** This removes an avoidable runtime cost before E693 without
changing the evidence or accepting a different key. It is an implementation
improvement, not a decipherment or improved recovery result.

**Limitations.** The timing observations are single local calls, not a hardware
benchmark or prediction of whole-search speed. Large searches can still be
censored by the same limits. No historical or manuscript text was used here.

**Next step.** Bind this qualified adapter in a prospective E693 amendment,
preserving all original search, source, oracle-anchor, coverage and budget rules.

## Verification and local timings

Ten counter fixtures pass, including Unicode, prefix words, empty output and
counts beyond fixed-width integer sizes. The independent audit replays all
finite maps/boundaries and compares the entire output objects. An AST check
proves the search body differs only in function name and the counting callee;
the E692 trie, validation and gap comparator remain unchanged imports.

|Artificial stress case|Old count call|New count call|
|---|---:|---:|
|9,840 words, 36-character stream|0.0909 s|0.0020 s|
|29,523 words, 60-character stream|0.4583 s|0.0119 s|

These one-off measurements are descriptive only. Both cases include every ABC
word up to a fixed maximum length. A separate binomial inclusion–exclusion
formula verifies the number of bounded positive-part compositions; all word-
division counts and the first two witnesses agree with the original method.

The first pre-freeze test file had an extra closing parenthesis in a Unicode
fixture. Its original version/failure note remain; only that syntax was fixed
before freeze. No algorithm or scientific outcome was changed after testing.
Qualification and audit take seconds; all physical storage guards are clean.
E693 had not yet been prepared or executed. No new source/native/protected data,

[Protocol](../experiments/E694_EXACT_SEGMENT_COUNT_SCALING_PROTOCOL.md),
parity outputs,
[independent audit](../results/E694/v1/independent_audit.json).
