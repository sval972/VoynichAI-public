_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1336 — Both word-reuse laws helped, with a small lead for the growing pool

4 November 2026. Cycle 53 block 1. Freeze `a01b307623`.
Primary outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

We tested two ways to reuse earlier words when predicting a complete
spelling. One draws from all earlier words of the required length,
counting each occurrence. The other uses just the most recent eligible
word. They see the same prefix, know every word length and use the same
fixed reuse probability of 1/128. Every target pays its full spelling
probability, including words that have never appeared before.

Both rules predicted better than the local spelling model alone in
both transcriptions. The growing pool led by .017 bits per line in ZL
and .018 in IT. Both intervals were positive, while both means fell
below the preset .02 margin and the intervals extended beyond it.
The direct comparison therefore establishes neither a practical winner
nor equivalence.

Next screen whether the propensity to reuse persists for an entire
line. A line-level mixture can make different joint predictions from
independent reuse decisions even when both have the same average
reuse probability and donor pool. That question concerns clustering
of reuse opportunities. The present test supplies no historical
copying mechanism, reading or intermediate breakthrough.

## Frozen results

Effects are bits per visible line, equally weighted over physical groups.

| Contrast | ZL mean and 95% range | IT mean and 95% range | Pooled ZL / IT |
| --- | ---: | ---: | ---: |
| Pool minus recent | .017254 [.000723, .038243] | .018089 [.001544, .039350] | .011597 / .014157 |
| Pool minus base | .096876 [.030783, .181277] | .097432 [.030736, .180753] | .059737 / .059610 |
| Recent minus base | .079623 [.015279, .166757] | .079343 [.012128, .163861] | .048140 / .045453 |

There were 4,968/5,023 visible words in ZL/IT and 2,172/2,242 slots
with an earlier same-length donor. The rules could disagree at 839/886
positions in 36 groups in each witness. Older donors matched when
the recent donor did not at 57/62 positions, while recent donors
matched at 117/119. Six ZL and seven IT groups favored recent over pool.
All 679 shared lines and 43 groups remain.

## Verification and closure

The base word forecasts telescoped to the archived model's length-conditional
tail law. Independent suffix, row, donor and mixture calculations reproduced
all group scores and paired draws. Sixty source-free checks passed.
Producer and audit took 31.35 and 24.81 seconds. The compressed aggregate
packets occupy 563,823 bytes.

All ten exact derived TRAIN passes are closed. No new fit, original
annotation source, raw or protected material, image or external source
The secondary window was unavailable.
