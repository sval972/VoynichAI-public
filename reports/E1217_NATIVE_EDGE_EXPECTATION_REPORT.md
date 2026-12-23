# E1217 — The local model predicts part of the word-end advantage

## Plain language

We asked whether the manuscript's existing spelling model can predict
the advantage of counting from a word's end. We gave it the word's
length and the final glyph of the preceding word. It then considered
every possible spelling of the current word under its usual local rules.
We compared its expected score with the already recorded score from
the manuscript, without recalculating the observed scores.

The model predicted an end advantage in both transcriptions. Its
expected gains were smaller than observed. The remaining gap was
positive in IT, while the ZL range included zero. The result leaves
joint adequacy unresolved. A separate test on two scholarly readings
of the same historical words can show whether documented abbreviation
changes this measure.

## Frozen outcome

Freeze `5162fd1aef`, `UNRESOLVED`, independent `AUDIT_PASS`.
Equal physical-group means in bits per differing glyph. Both views
keep the exact E1213 cohort and observed point scores.

| Witness | Observed END over START | Expected under AGE_SEP | Residual | Paired residual range |
| --- | ---: | ---: | ---: | ---: |
| ZL | .039780 | .012299 | .027481 | [−.006800, .059138] |
| IT | .048188 | .019693 | .028495 | [.001272, .056297] |

The expected means are about 31% and 41% of the corresponding observed
means. These descriptive ratios do not measure causal shares. Neither
joint directional rejection nor equivalence passed. The test
conditions on actual length and preceding final glyph, so it does
not evaluate complete word or line generation. The outcome identifies
no missing mechanism, language or meaning.

All 2,137 lines, 86 witness-specific groups and 3,108/6,808 differing
targets remained. Four source-free checks passed, including exhaustive
word enumeration with a structural-zero address. The independent
backward-reward calculation matched the prefix-completion calculation.
Producer 10.92 s, auditor 11.51 s. Four exact TRAIN frame and twelve
numeric archive passes closed. E1214's failure scope remains closed.
See the [protocol](../experiments/E1217_NATIVE_EDGE_EXPECTATION_PROTOCOL.md),
results and closure.
