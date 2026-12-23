# E1255 — Whole-form attestation remains unresolved at fixed transitions

4 November 2026. Cycle 37 block 1. Freeze `bcce800fba`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

We asked whether a recorded word is more likely to occur elsewhere
than alternative spellings made from exactly the same adjacent glyph
pairs. The alternatives also kept the first and last glyphs and the
word's length. We generated every compatible spelling within the
fixed computational bound and looked for each one on other training
folds. A model that uses only adjacent transitions gives those
spellings the same conditional probability.

About 1.2% of eligible word occurrences had more than one compatible
spelling. The recorded forms occurred elsewhere slightly more often
than the uniform reference expected. The gain was small in both
transcriptions, and both resampling ranges included zero. The test
leaves a whole-form preference unresolved. Most words already had
a unique spelling once their actual transition counts were supplied,
so this comparison says little about how those counts arise.

Next apply the same within-word test to aligned abbreviated and
expanded historical readings. Earlier historical work used paired
suffix exchanges, which leave different alternatives available.

## Frozen evidence

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Eligible noninitial occurrences | 4,917 | 11,766 |
| Total transition classes | 1,619 | 2,982 |
| Classes with more than one spelling | 52 | 126 |
| Occurrences in those classes | 58 | 146 |
| Physical groups contributing / eligible | 22 / 42 | 30 / 44 |
| Classes over the computational cap | 0 | 0 |
| Equal-group attestation excess | .00492 | .02367 |
| Paired 95% resampling range | [−.00985, .02197] | [−.01814, .06955] |
| Prefer-attested mean log₂ gain | +.00100 | +.01455 |
| Avoid-attested mean log₂ gain | −.00885 | −.03258 |

Both support gates passed. Neither view reached the required .05
attestation excess and positive lower bound. The reverse criterion
also failed. The scores concern only the variable classes, with
the full singleton and group accounting retained. First-order
transition probabilities cancel within a class because the initial
and terminal units and all directed transition counts are fixed.
Higher-order dependencies, learned whole forms and physical units
remain separate hypotheses.

The producer traversed outgoing edge counts. The auditor used
independently ordered incoming queues, reconstructed off-fold
counts by subtraction, and replayed the group resampling with
separate arithmetic. Output hashes differ because of floating-point
rounding in the resampling. Exact spellings, counts and rational
terms agree. Both receipts and all four hashes were verified. Four
derived TRAIN frame passes are closed. Related transcriptions and
adaptive TRAIN use limit inference. No reading or intermediate
breakthrough is certified.
