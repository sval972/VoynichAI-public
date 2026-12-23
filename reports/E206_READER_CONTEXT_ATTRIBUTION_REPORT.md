# E206 — Where wider image context improves the practice reader

2026-10-04. Adaptive analysis of frozen E198 outputs; no new training or held-out data.

## Finding

All three registered directional questions pass: the paired wider-view beam reader has fewer expected omissions and emits more labels in EACH of four practice sources, while omissions remain its largest pooled error category. The analysis independently verifies all 2,048 output graphs, 66,655 rational edge contributions and all class/position/substitution summaries. All 23 scientific fixtures and 225 exhaustive short controls agree. The 1,024 near-view records and every near-view summary family reproduce E195 exactly after the registered arm-name substitution.

## Complete pooled practice results

Every configuration has 176 lines and 3,917 reference labels. Means average uniformly over all equally optimal edit alignments; these are mathematical diagnostics, not physical error probabilities. The pooled character error rate weights characters; E198's headline macro rate weights the four sources equally, so these rates differ.

| Arm | Decoder | Emitted labels | Edit errors | Pooled CER (%) | Mean omissions | Mean substitutions | Mean insertions | Lines with ambiguous optimal alignment |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| paired_near | greedy | 2610 | 1858 | 47.4343 | 1360.557504 | 443.884992 | 53.557504 | 137 |
| paired_near | beam32 | 2680 | 1782 | 45.4940 | 1283.174277 | 452.651445 | 46.174277 | 138 |
| mispaired_near | greedy | 1023 | 3252 | 83.0227 | 2895.946624 | 354.106752 | 1.946624 | 167 |
| mispaired_near | beam32 | 1290 | 3134 | 80.0102 | 2632.116660 | 496.766679 | 5.116660 | 171 |
| paired_wide | greedy | 2873 | 1573 | 40.1583 | 1110.587315 | 395.825370 | 66.587315 | 117 |
| paired_wide | beam32 | 2930 | 1517 | 38.7286 | 1050.425346 | 403.149308 | 63.425346 | 112 |
| mispaired_wide | greedy | 1059 | 3275 | 83.6099 | 2861.834166 | 409.331668 | 3.834166 | 169 |
| mispaired_wide | beam32 | 1299 | 3139 | 80.1379 | 2624.899060 | 507.201881 | 6.899060 | 166 |

## Each source, paired beam reader

Differences below are wider minus near. No source is omitted, and no pooled improvement substitutes for a source-specific failure.

| Source | Lines | Reference labels | Near emitted | Wide emitted | Emitted difference | Omission difference | Substitution difference | Insertion difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fit01 | 73 | 1187 | 856 | 941 | 85 | -73.445024 | -38.109951 | 11.554976 |
| fit02 | 48 | 1408 | 876 | 971 | 95 | -91.642598 | 12.285195 | 3.357402 |
| fit03 | 41 | 864 | 564 | 622 | 58 | -54.827976 | -11.344048 | 3.172024 |
| fit04 | 14 | 458 | 384 | 396 | 12 | -12.833333 | -12.333333 | -0.833333 |

The wider paired beam emits 250 more labels and makes 265 fewer edits overall. Expected omissions fall by 232.748931, substitutions fall by 49.502137, and insertions rise by 17.251069. These operation changes sum exactly to the edit-error change. The fraction assigned to each category depends on averaging every optimal alignment; selecting one convenient alignment would hide uncertainty.

## Qualification and limits

Across all practice configurations, 1,177 of 1,408 FIT output/reference pairs have multiple optimal alignments. The independent verifier reconstructs successor graphs and exact Fraction event counts; it does not obtain expected edges from the production attribution function. Exhaustive source-free controls enumerate 6,185 paths before FIT analysis. Every background/original-added subset and class/position/substitution row remains in the machine artifacts, including incorrect-label controls and all 80 generated backgrounds.

The questions were registered after E198 error rates were seen. They diagnose that fitted endpoint and are not unseen predictions. Wider context also changes receptive support and padding; the results do not isolate one causal factor. Greater output length can add mistakes, and generated-background refusal still fails in E198. These labels are documentary known-script practice labels, not certified physical glyph identities or Voynich readings. No native, CAL, FINAL, unselected or author-test text entered this analysis. Both guarded CPU runs finish with zero new storage events.

## Plain-language explanation

**Question.** Why did giving the image reader a wider view improve its practice results?

**Approach.** We compared the old and new readings with their known answers, keeping every equally good way of aligning the strings rather than choosing whichever made the result look best.

**Findings.** The wider reader leaves out fewer characters in every practice source. Missing characters still account for most of its errors. It also makes slightly more extra-character errors overall.

**Limits.** This is a diagnosis of examples used for practice. It does not demonstrate accurate reading of unfamiliar handwriting or decipher the Voynich manuscript. The wider reader still sometimes produces a character on a generated blank.

**Next step.** Register a controlled test of an omission-directed training change on the same practice material, with matched wrong-label and blank controls. Preserve the existing calibration failure and require a frozen evaluation before any claim about unfamiliar writing.

[Protocol](../experiments/E206_reader_context_attribution_protocol_v1.md), exact comparisons, all attributions, [independent audit](../results/E206/v1/validation.json).
