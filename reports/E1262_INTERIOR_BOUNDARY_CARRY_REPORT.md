# E1262 — Previous-word ending does not clear the interior carry criterion

4 November 2026. Cycle 38 block 3. Freeze `9b12b37e1c`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

We asked whether the ending of the previous word helps predict the
inside of the current word. Every candidate spelling had the same
first two and last two glyphs and the same adjacent glyph counts.
One model used the ending of the immediately preceding word, a
second used the ending of the line's opening word, and the pooled
rule used only the current word's local glyphs.

The immediate-ending model beat the opening-word model in IT but
had a lower point score in ZL. It failed to improve on the pooled
rule in either transcription. The audit agreed. The result leaves
interior carry unresolved at the tested binary split and weighting.
The established preceding-y association with initial q concerns a
different prediction at the boundary.

Next check which directional scores are mathematically distinguishable
when word edges and adjacent-transition counts are supplied. That can
separate genuine differences in ordering predictions from differences
introduced by smoothing forward and backward models.

## Frozen results

| Contrast | ZL EVA, bits per word | IT EVA, bits per word |
| --- | ---: | ---: |
| Previous ending minus opening ending | −.14740 [−.57062, .22107] | +.19732 [.04627, .38631] |
| Previous ending minus pooled | −.12890 [−.60001, .32754] | −.30308 [−.93860, .14813] |
| Opening ending minus pooled | +.01850 [−.27441, .42741] | −.50040 [−1.11146, −.06548] |

The gate passed with 36 and 83 fixed-edge variable words in 19 and
21 groups. The donor flags differed for 12 ZL and 32 IT words, in
10 and 14 groups. The descriptive discordant-only point estimates
favor the previous over the opening ending by .31213 and .13835
bits per word. These estimates do not replace the full primary
comparison or show an improvement over the pooled rule.

The audit reconciled both occurrence sources, constructed off-fold
counts by subtraction and checked exact probabilities, scores and
group draws. Both receipts and output hashes were checked. Eight
derived TRAIN output passes are closed. The source-free fixture
initially assigned an invented edge context that also occurred in
an interior position. That fixture was corrected before freeze, and
its original failure was retained. The qualifying run exercised the
same receipt construction used by the native phases.

This conditional comparison uses related and adaptively reused TRAIN
transcriptions. It does not establish the absence of all cross-word
dependence, an underlying process or an intermediate breakthrough.
