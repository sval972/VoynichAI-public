# Most sheet-private spellings occur only once

19 December 2026. **628 of 665 private spellings (94.44%) are singletons in the full enrolled inventory. Only 37 (5.56%) repeat.** The one-offs would be private under any partition that places each occurrence exactly once. They do not establish a vocabulary specific to a sheet. This is an exact description of one finite inventory, without a probability test.

## What the accounting changes

A spelling counted on multiple sheets necessarily spans lines. The [published margins](PRIVATE_SHEET_SHUFFLE.md) guarantee 218 such types. Among the private spellings **zero to 37** could span lines by this accounting. The upper limit replaces the [exploratory 542](SAMPLED_LINE_RECURRENCE.md) with a deterministic one, giving at most 255 spanning types overall. These are necessary bounds. Neither endpoint is asserted attainable on the actual lines. A repeated spelling can occur entirely within one line.

| Positions of two distinct tokens | Equal-spelling pairs | All unordered pairs | Equal per 1,000 |
|---|---:|---:|---:|
| Same sheet | 2,560 | 436,855 | 5.860 |
| Different sheets | 6,587 | 1,610,421 | 4.090 |

The pooled within-sheet rate is 1.433 times the across-sheet rate. This weights possible token pairs, not sheets equally. Words appearing on several sheets can contribute to **both** rows. Frequent spellings can dominate because f tokens produce f(f−1)/2 pairs. Pairs share tokens, lines and sheets. No significance, causal explanation or independent witness replication follows.

## Why this works

The [frozen procedure](../experiments/SHEET_PAIR_ACCOUNTING_FREEZE.md) uses the [E2393 full block](E2393_PRIVATE_HAND_STOCK_DECISION.md) and [E2394 full-block omissions](E2394_MATCHED_HAND_STOCK_DECISION.md). All full singletons are private. Omitting a sheet can both remove singletons and create others from previously repeated types, so a change in singleton total does not locate the originals. Within-sheet equal pairs survive four of the five omissions and across-sheet pairs survive three. Subtracting three times the full pair count from the sum over omissions isolates the within component. Squared frequencies provide the arithmetic cross-check.

The [invention check](../tools/sheet_moment_inventions.py) also held the six **complete type multiplicity tables** fixed. On one invented sheet put two copies of one type on the first line and two of another on the second, both types absent elsewhere. Redistribute one of each to each line. All line lengths, full and omission counts and pooled equal pairs stay fixed. Two private types now span lines instead of none. This proves a gap in what the summaries measure, without claiming anything about which lines actually share a spelling.

## Evidence decision

Do not use the 665 private types as 665 examples of recurring local vocabulary. To count recurring private types one needs the independently authorized aggregate number of those 37 touching at least two distinct lines. To distinguish excess within-line repetition from concentration across different lines on a sheet would additionally require separating equal-token pairs and opportunities by line relation, with a defensible comparison accounting for line lengths and dependence within pages. [The exchange audit](SHEET_EXCHANGE_SPACE.md) shows why whole-side rearrangements at the fixed capacities supply no contrast. No further access or scoring here.

**Execution closed.** The six tree bindings, invented comparisons, substituted inputs, refusals and preflight passed before the clean local freeze at `6e43f0f94f`. The one authorized run completed with only the four permitted integers. No real counts arrays or omission-specific moments were exported. No joins, draws, new enrolment or change to prior decisions. Do not rerun.
