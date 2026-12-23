_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E325: blind four-letter pattern recovery and reserved prediction

Independent grading and exact sequential arithmetic audit PASS; 5/5 registered gates PASS. At 192 training outputs, the decoder uniquely recovers the generating observable class in 95/96 worlds and improves reserved joint density in 93/96. **Zero unique labelled keys**: 24 coherent source/key descriptions remain equivalent within each class. [Frozen protocol](../experiments/E325_four_letter_blind_recovery_protocol.md); validation.

## Observations


Uniform prior over 1,152 descriptions induces uniform prior over 48 classes because all multiplicities are 24. All 384 likelihood/posterior decisions match independent sequential multiplication. All class probabilities sum to one; every single-description posterior remains <=1/24. Ties are retained rather than forced into arbitrary alphabet answers. Twelve scientific fixtures cover invalid inputs, unequal multiplicity, support, underflow and hierarchical joint prediction.

| Training outputs | Unique correct class | Multiple-class ties | Better reserved joint density |
|---:|---:|---:|---:|
| 1 | 0/96 | 96/96 | 46/96 |
| 8 | 11/96 | 19/96 | 74/96 |
| 64 | 75/96 | 0/96 | 91/96 |
| 192 | 95/96 | 0/96 | 93/96 |

The one incorrect n=192 class selection remains in the failure index; no seeds, profiles or thresholds were replaced. A single output leaves class ties in all 96 worlds, consistent with symmetry and sparse information. Class recovery does not remove the 24 source-label alternatives.

All 6,144 reserved outputs are scored in 384 forecasts with fixed training weights. Joint density is sum_h posterior_h * product_j p_h(output_j), with the same unknown class shared across the entire future sequence. It is compared with uniform-prior joint density. The exact gain ratio is at most 48 across the **entire** reserved sequence, not 48 per word; this bound concerns reweighting the same supplied family. Oracle density is grader-only. These are conditional finite-window probabilities, not natural-language corpus likelihoods or semantic accuracy.

Registered gates:

- all384_decisions_forecasts_12_fixtures_exact: **PASS**.
- all_alias_caps_ties_normalizers_and_48fold_joint_bound_valid: **PASS**.
- at_least72of96_n192_classes_recovered: **PASS**.
- at_least72of96_n192_heldout_joint_improved: **PASS**.
- operational_300seconds_peak512MiB: **PASS**.

Decoder 40.742s, peak 30.32 MiB. Independent arithmetic 47.771s / total 89.645s; 35,633 previous hash bindings intact. All three actual-PID guards closed with no storage events. CPU only; native TRAIN/VAL/FINAL remain unopened, with no Azure, publication, researcher contact or reset.

## Inference, uncertainty and next step

The expanded known-family control is promising: recovery and prediction improve with more artificial observations. It does not prove that the actual manuscript belongs to this family. The two source profiles and writing process are supplied, and a candidate ranking can be confidently wrong when the true source is absent. The 24-way source/key symmetry remains an exact obstacle to source-letter interpretation. Next qualify whole-family refusal using existing universal inference, then separately test genuine missing-source and wrong-channel controls. No Voynich language, key, sounds or translation is established.

## Plain-language explanation

**Question.** Can the model recover a hidden pattern from a larger alphabet and predict new outputs?

**Approach.** Generate 96 small artificial datasets, hide their answers, train on increasing amounts of data and grade on separately reserved outputs.

**Findings.** With 192 examples it finds the right observable pattern in 95 of 96 datasets. Reserved predictions improve in 93. Yet each pattern still has 24 equally valid letter-labelled explanations.

**Limitations.** We supplied the candidate source patterns and writing rules. This is a successful control experiment, not a reading of the manuscript. A missing true source could still produce an incorrect winner.

**Next step.** Test a refusal mechanism and then deliberately omit the true source, so the method can say that none of its proposed answers fits well enough.
