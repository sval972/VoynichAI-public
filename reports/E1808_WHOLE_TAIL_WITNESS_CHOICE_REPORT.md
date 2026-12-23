# E1808 — The edit surplus survives either recorded whole line tail

## In plain language

We let each line take either transcription's complete
recorded tail, including its word breaks. This admitted
some positions the earlier alignment could not match.
For each pair of lines we chose the readings most
favorable to the copy-only model, even when those choices
could not all be made consistently across a page.

The edit surplus still exceeds the frozen margin in
both reference fits and every group deletion. The
weaker reference's group range stays just above zero.
This limits explanations based on choosing between
the recorded complete tails. Next make some specific
spellings equivalent and repeat the calculation in that
representation.

## Frozen evidence

**ROBUST_WHOLE_TAIL_CHOICE_EDIT_EXCESS**, **AUDIT_PASS**.
The two readings share 679 strict loci with 238 different
tails. The relaxed assignments retain at least 71,665
opportunities across 41 groups and at most 78,511.
At least 41,750 opportunities touch a differing tail.
Every contributing group has a guaranteed denominator.

| Fixed law | Lower mean | Group range of lower bound | Deletion range of lower bound |
| --- | ---: | ---: | ---: |
| ZL EVA | +.034130 | [+.011459,+.062296] | [+.023467,+.036021] |
| IT EVA | +.024309 | [+.000426,+.056372] | [+.013597,+.026291] |

The lower bound optimizes the adjusted score per eligible
pair. Its denominator changes with the word breaks and
known-stock counts. Each group extremum has a zero residual
certificate under independent line-pair choices. The .005
margin applies to the mean and every deletion. These
results use fixed other-fold word laws and literal EVA.
The model could also fail because of vocabulary, role or
spelling differences outside the represented choices.
The test does not cover within-tail mixtures, unpaired
lines, unrecorded alternatives or independent confirmation.

Freeze `300e40c32a60254adef80c30696649f7150e234e`.
Both exact derived E008 TRAIN passes closed. Producer
12.34 s, auditor 11.90 s, under 100 MB, maximum delta
1.39e−17. [Protocol](../experiments/E1808_WHOLE_TAIL_WITNESS_CHOICE_PROTOCOL.md)
and closure.
