# E2176. Historical interrupted variants stay within the fixed reference margin

## Plain-language summary

We looked at words of the same length with one differently
sized word between them in a documented medieval edition.
We compared their exact matches and one-symbol differences
with a shuffle that already knew the words on each page
and their line roles and widths. The differences fit within
two events per 1,000 original windows. Applying documented
expansions of the same width changed some observed matches
while leaving the adjusted result inside that margin.

This is a control on a width-only version of the Voynich
question. It gives one measured result in readable writing.
The manuscript analysis also used q/y markers and a different
spelling reference. The control does not establish that the
Voynich pattern is rare in historical languages or identify a
reading. Next compare where the changed sign lands under
three explicit manuscript models at the same recorded event.

## Fixed result

The exact derived E013 archive reproduces 59,158 accepted and
4,068 excluded records, 3,929 archived line events, 1,689
eligible complete lines and 25,839 noninitial original slots.
Width-neutral annotations affect 2,575 eligible later words.
Of 25,101 original same-role windows, 3,356 across 123 page
events are interrupted same-width returns. There are 514
returns with an edited endpoint in 118 page events. The conditional
reference supplies the complete local inventory, preserving
literal codepoints and the original roles. Intervals resample
whole page events with equal weight.

| Outcome | Original written | Width-neutral update | Paired residual change |
| --- | --- | --- | --- |
| Distinct one symbol | 234 events, −0.387 [−1.409, 0.751] | 214 events, −0.173 [−1.234, 0.917] | 0 gains, 20 losses, +0.213 [−0.154, 0.514] |
| Exact | 174 events, −0.647 [−1.654, 0.436] | 190 events, −0.738 [−1.837, 0.419] | 16 gains, 0 losses, −0.091 [−0.381, 0.230] |

The signed values are hits per 1,000 original windows after
subtracting the supplied page-inventory reference. All six
full comparisons meet the prespecified equivalence bounds.
The within-line distinct comparisons are also equivalent.
The two crossing-line distinct references stay open. The
paired crossing-line shift is equivalent. This distinguishes
changes to observed orthographic relations from changes to
their prominence against the local inventory.

## Verification and scope

The exact historical data were read once per phase. An
independent occurrence-pair audit produced byte-identical
output. A separate output verifier rebuilt the fixed geometry,
counts, statistics and all receipts. Phase compute was 3.05
and 6.12 seconds. Both historical passes close. No Voynich
or protected data entered this study. This control meets
no certified intermediate-breakthrough standard.

[Protocol](../experiments/E2176_HISTORICAL_INTERRUPTED_VARIANTS_PROTOCOL.md) ·
Closure
