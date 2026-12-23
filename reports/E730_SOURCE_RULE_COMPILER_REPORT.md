_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E730 — Checked source-derived sound conversion and rule inventory

16 October 2026. COMPLETE; fixed qualification grid CLOSED. No corpus or
native experiment and no original Rust execution. P1–P4 pass after the
preserved test-fixture correction described below.

## Plain-language explanation

**Question.** Can we turn the documented sound tables and joining rules into
usable components without silently changing what their source says?

**Approach.** We built a conservative spelling converter and a Python version
of the pinned rule generator. We checked the converter on every supported
literal spelling and pair of spellings, and checked every generated rule with
a separate source-derived calculation. Unsupported characters are reported,
rather than dropped or guessed.

**Findings.** The component handles 50 basic sound units and two separately
identified markers, with 57 literal input spellings. All 6555 conversion
questions agreed with the independent checker. The generator produced 1468
distinct literal rules; every rule, its order, origin and explicitly separate
space-removal version passed the audit. The rules include one empty-right
case that the earlier restricted solver did not support.

**Significance.** We can now test a fixed, independently documented rule set
rather than learn character changes from the same examples we want it to
explain. Preserving alternatives, spelling choices and unsupported cases
makes a later positive or negative result easier to interpret.

**Limits.** This is an audited source-derived port, not evidence that we ran
or exactly reproduced the full original software. We did not reproduce its
whole splitter, dictionary, grammatical checks or ranker. No Sanskrit corpus
result or Voynich interpretation follows from these qualification tests.

**Next step.** Register a conservative compatibility control on already
admitted external TRAIN material. First check whether complete, unflagged
source blocks are convertible under this fixed policy; preserve failures
and stop that control if it has no eligible material. Keep it separate from
new manuscript claims or a learned decoder.

## Exact scope and source

Source revision `8da2f90bee3ce1c07505fa432fc3729e3f7e02ea` of
[Vidyut](https://github.com/ambuda-org/vidyut/tree/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea),
admitted under E728/E729. Those checkpoints preserve raw bytes, git blob/SHA256
checks, static-read scope, license declarations/payload context and the
unreviewed common_maps upstream provenance. No additional sources were fetched.

The converter deliberately selects the registered 50 basic sound keys and
two typed markers. It retains all literal IAST aliases under those keys and
requires a unique single ASCII SLP1 unit. Dependent signs, empty virama,
whole-symbol OM, accents, digits and other extensions remain in an exclusion
ledger. This is an experimental policy, not a reproduction of the upstream
transliterator or a statement that the excluded material is invalid Sanskrit.

Longest literal matching is explicit. Converting `ai` as a word differs from
converting supplied components `a` and `i` separately; the same issue occurs
with aspirates. Component boundaries are preserved. No normalization or case
folding occurs. A failed conversion returns no accepted unit stream, with
the original input, first unsupported offset and diagnostic consumed spans.
All successful spans reconstruct the exact original spelling. Marker units
are not described as ordinary phonemes.

The generator port follows the entire pinned
[generator source](https://github.com/ambuda-org/vidyut/blob/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-sandhi/src/generator.rs),
including its actual loop domains rather than broader comments. The ik loop
omits x/X; the ec routine has no general o loop. Unusual consonant cases,
nasal markers and avagraha remain unchanged. Source-line ranges, function,
branch, iteration inputs, rule IDs and source hash accompany every row.
Possible duplicate rows would be retained; none of these literal triples
is duplicated in this fixed inventory.

Literal output strings remain unchanged. A named additional derivative removes
only ASCII U+0020 spaces, following the pinned splitter loader's explicit
policy. This is not permission to alter raw corpus tokenization or discard
other marks. The special empty-right rule is retained, with no silent extension
of E727's previously qualified grammar. Full splitter special cases, final
visarga alternatives, heuristic filters and dictionary/ranking are excluded.

## Qualification results

| Check | Result |
|---|---:|
| Scientific fixtures in repaired suite | 32 pass |
| Basic sound keys / marker keys | 50 / 2 |
| Distinct literal IAST spellings | 57 |
| Single-spelling queries | 57 |
| Ordered pairs, converted as separate components | 3249 |
| Same pairs, converted as complete concatenated words | 3249 |
| Total independently checked conversion questions | 6555 |
| Generated literal rows / distinct triples | 1468 / 1468 |
| Rows containing literal spaces | 1427 |
| Rows with empty right side | 1 |
| Corpus/native questions | 0 |

The verifier imports none of the producer parser, lexer or generator helpers.
It separately reads the admitted constant tables, uses direct longest-width
lookup, and constructs a declarative rule domain in source call/loop order.
It checks every conversion record, table/alias/exclusion ledger, source span,
triple/order/branch/range/hash and literal versus compact result. This is a
Sanskrit review or execution-equivalence proof against Rust.

Qualification CPU time was about 0.416 seconds, excluding guard startup. The
independent audit also completed locally. No long machine run, GPU, install,
Azure resource, protected-text access or reset was needed.

## Preserved failure and disposition

The original suite had one failed fixture: its string mutation changed an
earlier, unselected script table rather than IAST. The restricted parser
correctly ignored that table, so the intended rejection was never exercised.
The failed 32-test result, original fixture and frozen code remain under v1.
An additive inherited fixture targets IAST explicitly; v2 reran all 32 tests
and the full qualification grid. **Neither production component changed.**
All storage guards were clean. This was a test-target error, not a disk error
or repaired linguistic outcome.

A broad inventory command separately encountered permissions on an old
environment directory; the notice is retained and that directory was left
untouched. Research used the existing CPython313 runtime and scoped files.

No new empirical language result is claimed. E724–726 forecasts/locality,
E727 restricted relation and E728/E729 intake scopes remain closed. The next
control must declare eligibility, source QA oracles, spacing/unit policy,
empty-right handling, ambiguity and censoring before reading new outcomes.
