_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1357 — Exact-length overlap limits the archived word-count comparison

4 November 2026. Cycle 57 block 2. Freeze `fb7c35e53b`.
Outcome `UNASSESSABLE_LENGTH_OVERLAP`. Independent `AUDIT_PASS`.

## Plain-language account

Earlier complete-line generators produced more words and more
glyphs per line than Voynich. We asked how much of the word-count
gap would remain at the same glyph length. For each physical group
we used all 39 archived cohorts to estimate how many words each
model produced at each exact nonspace length.

Most observed lines had enough generated examples at their lengths.
The coverage was uneven across groups. A group needed at least
half its observed lines matched under both models. Only 23 ZL
groups met that rule, against 25 required. IT had 31. The joint
gate stopped the run before estimating the conditional gap or its
decomposition.

The original finding that these generators overproduce words and
glyphs remains. This comparison leaves open whether they insert too
many spaces at the same length. Next check whether the frozen
probability laws can directly compute word-count distributions at
a specified length. That would be a different test using exact
probability mass instead of matching a finite set of archived
draws. Review the earlier length and count projections before
registering it. This block established no intermediate breakthrough.

## Frozen support

| Reading | Observed lines | Matched by RESET | Matched by CONTINUOUS | Common groups / total |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 682 | 596 | 572 | 23 / 43 |
| IT EVA | 1,575 | 1,485 | 1,488 | 31 / 45 |

The minimum overall match coverage was 70 percent per model and
reading. All four line coverage checks passed. ZL missed the
minimum common group count. Matched generated lines were
5,194/5,029 for ZL and 16,935/16,575 for IT. All numeric
length cells and original read records are retained. The
archived models still generated their own lengths and words.

## Verification and closure

All 96 focused checks passed. The audit independently counted
nonspace glyphs, checked all original identities, and reproduced
the support and absence of effect estimates. Both packets are
byte-identical at 92,754 bytes each. Each phase verified 2,257
observed lines, 176,046 accepted generated lines and 46,335
rejected-attempt counts. Producer and audit took 2.70 and 3.04
seconds. Four derived TRAIN and 1,560 archived checkpoint passes
secondary window was unavailable.
