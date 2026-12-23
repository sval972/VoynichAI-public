# E2069 — The historical width comparison stopped at an incorrect census check

## In plain language

We tried to compare a readable medieval edition before and after
applying only documented expansions that preserve word length.
The test would measure how much the recorded order changes the
minimum number of words that a simple copying rule has to start
independently. The producer stopped when it tested our expected
number of width-preserving expansions. We had mistaken an older
count of changes that were not exactly one character longer for
a count of all changes in width. Those are different questions.

The original checkpoints preserve the actual accepted-word and
width counts. They do not preserve the order-cost comparisons.
The producer pass is closed and the unused audit is retired.
Next test a different source of uncertainty on the Voynich
training material. Keep the same recorded positions and widths
in both transcriptions and ask whether choosing either full page
reading preserves the order cost.

## Original failure

**UNASSESSABLE_CENSUS_ASSERTION**, freeze `73cfffa6aff4d5ee500c9d75f0f70f91f4ddf5f0`.
The original producer completed 123 PAGE_COMPLETE checkpoints
and reached its final historical count check after 10.129 s,
with peak 260,136,960 bytes. The checkpoints sum to 59,158
accepted words, 5,900 changed records with identical codepoint
width, and 15,375 changed records with a different width.
The marked changes sum to 21,275 as expected. The group count
mistake is in E2069's expected width split of 12,346 / 8,929.
E2039 uses its WIDTH_DIFFERS status for any expanded length
other than written length plus one. It does not measure
the E2069 width-preserving selection.

These are producer checkpoint counts, without an independent
audit. The original traceback and receipt are retained. No
comparison estimate, result archive or completion receipt was
recorded. Do not correct this scope by a second actual pass
or backfill the missing graph statistics. One exact E013
derived paired source pass is used. Auditor retired unopened.
Both phases closed. No protected, image, raw or external data.
[Protocol](../experiments/E2069_WIDTH_CONTROL_ORDER_PROTOCOL.md) |
Failure |
Closure
