# E1779 — Alignment adjustment restores shared rate capacity

## In plain language

The last test found that the original word laws make shared
link strengths impossible. Those word laws learn from all
eligible strict words, while evaluation uses only positions
where the transcriptions agree. We estimated each word's
chance of being in that agreement sample using other groups,
then used those estimates to adjust its probability.

With the adjusted probabilities, the model can fit both
transcriptions' rates using the same strengths. The adjusted
law gives slightly higher scores to held words, but the
improvement does not meet the frozen evidence rule. This
shows that the incompatibility depends on the choice of
word probabilities. It does not yet establish the proposed
correction as a better predictor. Next test the adjusted
law with link strengths learned on separate groups and score
the exact held word pairs.

## Evidence and limits

The scoring cohort contains 3,508 aligned familiar positions
in 43 groups in both views. ADJUSTED minus RAW gains are
+.008054 [+.003958,+.011943] bits per word in ZL and
+.003228 [−.017865,+.023564] in IT. The .01 point margin
is missed in both views, and the IT range crosses zero.

The rate cohort remains the same 68,600 pairs in 41 groups,
with 1,696 exact and 4,813 one-edit matches. RAW reproduces
the common obstruction with separate feasibility in every
panel. ADJUSTED common capacity holds in all 42 full and
deletion panels, stable to the numerical guard.

| View and law | Independent exact rate | Independent one-edit rate |
| --- | ---: | ---: |
| ZL RAW | .01129068 | .04256740 |
| IT RAW | .01372786 | .05279324 |
| ZL ADJUSTED | .01125233 | .04165965 |
| IT ADJUSTED | .01155127 | .04508221 |

The adjustment narrows the difference between the two
baseline predictions. Feasible strengths can use the
observed rates. These are conditional results on related
TRAIN views and give no historical cause, language or
meaning evidence. The frozen outcome is COMMON_CAPACITY_ONLY.

AUDIT_PASS, maximum numeric delta 2.88e−14. Both E008
derived TRAIN passes closed. Producer 50.07 s and auditor
53.23 s, each under 128 MB. No protected, raw, prior
outcome or outside access.
[Protocol](../experiments/E1779_ALIGNMENT_SELECTION_MARGINAL_PROTOCOL.md)
and closure.
