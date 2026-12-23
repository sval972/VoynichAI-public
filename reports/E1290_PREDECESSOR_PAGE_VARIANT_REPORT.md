# E1290 — Earlier page words improve spelling prediction

## Plain language

Previous comparisons gave the model the words already on the
target line. Here we gave it only donor words from earlier lines.
One model favored spellings that differ by one or two glyphs
from words on the verified previous line. Another used the same
rule with words from older lines on the same page. A third used
the spelling model alone. All three were given the target length
and the same preceding glyph on the target line.

Both earlier-line models improved prediction in both transcriptions.
The uncertainty ranges leave open whether the immediately preceding
line is more informative than the older page vocabulary. Exact
matches did not earn a bonus from the matching donor, but a word
could still earn a bonus through a different donor. The next test
should compare a model that rewards exact repetition with one that
also rewards nearby spellings, using the same older page pool.

## Frozen comparison

Freeze `0b653b1b36`. Both phases reproduced 221 ZL and 1,059 IT
verified links. Of these, 193 and 994 had older donor lines.
Both score gates passed, with 984 ZL targets in 31 groups and
5,819 IT targets in 41 groups. One IT target had identical donor
distributions, and stayed in the test.

| Contrast, bits per target | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| Previous line minus baseline | +.11062 [+.05601, +.16680] | +.05012 [+.02940, +.07421] |
| Older page minus baseline | +.08030 [+.03777, +.12674] | +.04706 [+.02189, +.07184] |
| Previous line minus older page | +.03033 [−.04737, +.10770] | +.00306 [−.01897, +.02747] |

These means weight physical groups equally. The pooled head-to-head
differences were +.00185 and −.00839. Both donor laws clear the
baseline pairwise criterion, while neither beats the other. The
registered three-way result is `UNRESOLVED`. Output keys use
`far` for the older page, as the scorer inherits E1289's labels.

Six owned checks and both metadata preflights passed. The producer
(18.80 s) and independent probability audit (19.57 s) agreed.
Four derived TRAIN frame and twelve numeric archive passes closed.
The transcriptions share manuscript material. This is predictive
evidence of a spelling association on reused TRAIN material, with
length, geometry and boundary glyph supplied. It does not establish
historical writing order or copying, and does not meet the standard
for a certified intermediate breakthrough.

See [the protocol](../experiments/E1290_PREDECESSOR_PAGE_VARIANT_PROTOCOL.md)
and the closure.
