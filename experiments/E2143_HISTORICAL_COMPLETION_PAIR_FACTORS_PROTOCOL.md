_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2143. Historical change in pair information at an ordinary space

## Observations and predictions

E2119 reports extra information about the pair facing a
space in both Voynich transcriptions after accounting for
the separate signs at word ends and beginnings. E2118
finds that changing actual written spellings in the
score, while the longer stopping increment remains
equivalent. Neither partitions that historical first-order
score change into the single-sign terms and their
additional inside-word pair compatibility.

The historical change can alter the pair increment even
though writing length and all true cut locations are
unchanged. A signed result establishes the direction
for this intervention and law. A practically equivalent
increment with changed edge performance separates those
effects for this study. An open result leaves the distinction
unresolved. No causal conclusion about Voynich follows
from similarity, difference or magnitude.

## Input and paired target

`data/processed/E013/v1/aligned_records.jsonl.gz`,
SHA256 `3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
Edition Karl Gunnar Johansson, Menota v0.9.9, CC BY-SA 4.0.
Reuse E2118's accepted original complete lines, codepoints,
line roles, source order and five hash-sorted page folds.
Fit the same INTERIOR full words on the other page events
with equal weight for each recorded written and expanded
version. Apply the expansion only at documented marked
equal-codepoint-width words. Copy all other forms exactly.
Keep all exclusion counts and full provenance inventories.
Do not read raw TEI or E013's separate run archive.

Use the exact E2118 adjacent INTERIOR word-pair roster.
Both original words are at least two signs with distinct
widths, and at least one is actually edited. Both versions
give every law their joined tape with the same two unordered
widths. Score which of those two width orders places the
original gap. The two words must share an original line as
guaranteed by the preserved line roles. There is no change
to the number or location of actual spaces.

One producer and one independent auditor pass on only this
derived file. Literal lookup.
The lookup miss is not evidence of new or independent use.
Manual reconciliation identifies E2099, E2112, E2118 and
E2127 as prior exact derived-archive uses, with those runs
closed. E1904's censored original and retired passes remain
unreopened. E2119's TRAIN source is not read. No raw text,
protected readings, images or retrieval.

## Complete probabilities at the two candidate cuts

Use E2118's exact first-order stopped Unicode word law.
Its probabilities are estimated once per off-fold training
pool and used for both versions. Let S(x) be the stop
probability after x, P0(y) be the first-sign distribution,
and C(y|x) be the continuation probability conditional
on continuing after x. Compute pooled continued sign
probability M(y) from the same weighted fitting words
strictly after the first sign, plus one pseudo-observation
spread over Unicode scalars excluding the terminal symbol.
At a cut with x and y facing, compare

- STOP, log2 of S(x) over 1−S(x).
- ONSET, log2 of P0(y) over M(y).
- PAIR, log2 of M(y) over C(y|x).
- EDGES, the sum of STOP and ONSET.
- FULL, the sum of all three.
- FAIR, equal likelihood at both cuts.

Subtract the alternative cut's value and normalize as a
binary probability. For FULL, all other factors in the
raw pair of stopped word probabilities cancel, leaving
exactly original E2118 ONE. EDGES is the same complete
stopped word law with continued sign choice pooled across
predecessors. Both candidate width orders have the same
common width mass. The independent auditor computes both
complete stopped-word products by traversing each candidate
word, checks both reductions and sums fitting counts by
subtracting the held pages from all pages. No score is
declared unchanged until the two evaluated values agree
and the exact facing pairs at both cuts are identical.

## Primary and limits

The primary EDITED outcome is expanded minus written
change in FULL over EDGES. It requires 200 choices and
25 page events. PAIR_EXERCISED, where at least one of the
two facing pairs changed, and STOCK_MATCHED, where both
cut candidates have the same number of known complete
words within each version, require 150 choices and 15
page events. Neither companion rescues the primary.
Report separate baseline levels in each version. Other
diagnostics are FULL over FAIR, EDGES over FAIR, STOP and
ONSET over FAIR, PAIR over FAIR, and EDGES over STOP and
ONSET, in this order after the primary.

Use equal page-event means, 2,000 paired draws, and the
established positive/negative/equivalence tests with a
.02-bit margin and every page-event deletion. Seed
2143000 plus 100 per panel and the contrast index.
Reproduce E2118's published cohort counts and ONE over
FAIR levels before interpreting results. These are
fixed-fit estimates in a selected readable edition.
A formal comparison does not supply historical meaning
to Voynich or establish new manuscript evidence.

Qualify dependent and predecessor-independent continuation
controls, binary normalization, edits outside both cut
neighborhoods, uncommon Unicode continuation, no-support
assessment, both complete owned phases and the 84
targeted regressions. Cap each phase at 240 seconds,
768 MiB memory, 1 MiB progress and 4 MiB result. Record
each completed page. Preserve original partials if a
source phase begins and fails. No retry after consumption.
Both exact E013 phases close on completion.
