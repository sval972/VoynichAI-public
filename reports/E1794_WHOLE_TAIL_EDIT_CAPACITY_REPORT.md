# E1794 — The edit excess survives exact agreement on whole line tails

## In plain language

We repeated the cross-line test using only lines where the two
transcriptions record the same complete sequence after the first
word. The previous alignment could use individual matching slots
even when other words on the line differed. We compared both the
original spellings and the versions with one leading q removed.

The surplus of one-edit relatives survives in both conditions.
Every comparison stays above the copy-only ceiling after removing
any one group. This shows the earlier result can be found without
partial line alignment. Next test the frozen comparison on the
authorized reused EVA pages, where the same whole-tail agreement
rule is available.

## Frozen evidence

**ROBUST_WHOLE_TAIL_EDIT_EXCESS**, byte-identical **AUDIT_PASS**.
Among 679 shared strict lines, 441 exact tails supply 3,063
slots on 80 pages in 43 groups, reproducing E1617's whole-tail
identity counts. The final eligible cross-line cohort has
29,915 pairs in 37 groups. It contains 860 exact and 2,257
one-edit pairs before contraction, 1,120 exact and 2,814
one-edit pairs afterwards.

| Witness fit and condition | Observed | Copy-only upper bound | Smallest full/deletion gap |
| --- | ---: | ---: | ---: |
| ZL original | .081979 | .042105 | .028188 |
| ZL leading q removed | .091598 | .049013 | .031171 |
| IT original | .081979 | .052832 | .017380 |
| IT leading q removed | .091598 | .060263 | .019846 |

The exact same observed words enter both witness comparisons.
The fitted word probabilities are separate and exclude the
query fold. Whole-tail agreement avoids partial-slot alignment
but may still select more familiar or easier-to-transcribe
forms. The experiment tests a specified exact-copy family
with supplied roles and off-fold familiarity. It does not
identify how the writing was produced or what it means.

Both E008 derived TRAIN passes closed. Producer 24.18 seconds,
auditor 35.95 seconds, under 100 MB. [Protocol](../experiments/E1794_WHOLE_TAIL_EDIT_CAPACITY_PROTOCOL.md)
and closure.
