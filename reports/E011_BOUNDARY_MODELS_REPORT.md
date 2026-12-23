_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E011: previous token endings improve conditional prediction

Completed 2026-09-19. Registered development experiment, all fixed configurations and seeds retained. No translation or main-holdout confirmation.

## Plain-language explanation

**Question.** Does the ending of one token help predict the beginning of the next, even after accounting for their lengths and simple positions in the line?

**Approach.** Keep our strongest existing model unchanged inside tokens. At the start of each non-initial token, compare a length/position control with two versions that also remember the previous ending: one uses an EVA character, the other a checked STA group. Fit each version on other training folios and score folios excluded from that fitting step. Then let each model generate complete lines using its own earlier output.

**Finding.** Both versions predict the next beginning better than the length/position control in every view and under both weighting choices. The generated lines now recover a substantial part of the neighboring-edge association that the earlier models missed. They still fall short of the manuscript's association and still produce too many different or unfamiliar token forms.

**A concrete example.** In strict ZL, prediction cost at token beginnings falls from 3.003 bits with length/position alone to about 2.928 bits with the preceding ending. Lower is better. The EVA-ending generator's association score is 0.115–0.138 bits, closer to the manuscript's 0.172 than the old model's approximately zero. These scores measure prediction and pattern matching; they are not a percentage deciphered.

**What remains unknown.** This does not show what the signs mean or whether the relationship comes from language, scribal conventions, encoding or a generation rule. Remembering an ending is useful, but usefulness alone is not a historical explanation. The two representations have very similar predictive performance, so this does not establish a correct alphabet.

**Next step.** Preserve this improved structural baseline and stop increasing its context for now. Strengthen the historical comparisons: recover source-faithful line/page structure and documented original/expanded readings. Several existing comparison exports have lost those boundaries, which prevents a fair test of linguistic or abbreviation explanations.

## Registered design

[Protocol](../experiments/E011_boundary_protocol_v1.md), [original draft](../experiments/E011_design_brief.md), root outputs, [independent validation](../results/E011/v1/validation.json), [next source-audit draft](../experiments/E012_design_brief.md).

The six existing views and five train-only physical-folio folds are unchanged. M2P is the E006 baseline. CTX adds a first-character table for capped previous/current EVA lengths and a second/middle/last token role. EDGE_EVA and EDGE_STA add the previous final codepoint or canonical source-specific unit above CTX. Every new count table uses fixed strength-20 backoff, with the original alpha-0.5 baseline. No smoothing or model search occurred.

Only non-initial token beginnings change. Every first token in a locus and all later characters retain M2P probabilities. In scoring, the already observed preceding token is causal autoregressive history; its ending precedes the target. In generation, the context comes from the model's own previous token. Supplied token lengths and locus token counts remain external information; boundaries and stopping are not predicted.

All surface probabilities are normalized on the same EVA outputs. STA changes a known previous-token context, not the current output alphabet, so no unit-sequence preimage comparison is involved. Exact synthetic full-locus sums equal one. The boundary endpoint uses non-initial first characters only; full-surface scores include everything.

## Conditional prediction

Primary equal-folio bits per non-initial first character, lower is better:

| View | M2P | CTX | EDGE_EVA | EDGE_STA |
| --- | ---: | ---: | ---: | ---: |
| ZL strict | 3.021291 | 3.003045 | 2.927550 | 2.927391 |
| ZL split | 3.051419 | 3.013457 | 2.931796 | 2.934542 |
| ZL join | 3.006675 | 2.979003 | 2.911787 | 2.913752 |
| IT (all policies) | 3.052508 | 3.021688 | 2.924201 | 2.929412 |

The registered added-context comparisons, CTX loss minus edge-model loss:

| View | Candidate | Improvement bits / boundary | Fixed-score folio resampling range |
| --- | --- | ---: | ---: |
| ZL strict | EDGE_EVA | 0.075495 | 0.044890 to 0.108712 |
| ZL strict | EDGE_STA | 0.075654 | 0.045510 to 0.107145 |
| ZL split | EDGE_EVA | 0.081661 | 0.049967 to 0.113082 |
| ZL split | EDGE_STA | 0.078915 | 0.047552 to 0.109056 |
| ZL join | EDGE_EVA | 0.067216 | 0.031967 to 0.100821 |
| ZL join | EDGE_STA | 0.065251 | 0.031054 to 0.099745 |
| IT (all policies) | EDGE_EVA | 0.097487 | 0.061915 to 0.132785 |
| IT (all policies) | EDGE_STA | 0.092276 | 0.058695 to 0.126940 |

Both candidates improve beyond CTX under equal-folio and boundary weighting. All registered fixed-score ranges for these gains are above zero on both boundary and full-surface endpoints. These are conditional 2,000-resample ranges over saved folio scores; they omit refitting uncertainty, are not population confidence intervals, and are not multiplicity-adjusted significance tests. IT's three identical policies are shown once and do not replicate the finding independently.


Full-surface equal-folio bits per original EVA codepoint, also lower is better:

| View | M2P | CTX | EDGE_EVA | EDGE_STA |
| --- | ---: | ---: | ---: | ---: |
| ZL strict | 1.847768 | 1.844699 | 1.831977 | 1.832051 |
| ZL split | 1.854078 | 1.847422 | 1.832605 | 1.833186 |
| ZL join | 1.875993 | 1.871651 | 1.860844 | 1.861240 |
| IT (all policies) | 1.880083 | 1.874767 | 1.857378 | 1.858371 |

The same candidate-over-CTX conclusion holds under codepoint weighting. CTX alone improves aggregate scores over M2P, but its strict-ZL fixed-score range crosses zero. EDGE_EVA versus EDGE_STA has a small mixed boundary ranking: STA is better by only 0.000159 bits in strict ZL, EVA by 0.001965–0.005211 in the other distinct views. Every direct boundary-comparison resampling range crosses zero. Do not call either representation historically correct or the candidates statistically equivalent. For a compact subsequent character baseline, retain EDGE_EVA with the STA sensitivity alongside it; do not refit either to all train folios yet.

## Generation: partial repair with a remaining mismatch

Three fixed seeds 20261031–33 for each new model give 54 new pools. All generations and diagnostics are retained. Strict ZL illustrates the joint result:

| Model | Corrected EVA edge MI | Distinct fraction at 256 draws | Novel fraction versus fitting vocabulary |
| --- | ---: | ---: | ---: |
| observed | 0.171500 | 0.746094 | 0.268039 |
| M2P | -0.004946 to -0.001002 | 0.791748 to 0.803711 | 0.368356 to 0.376100 |
| CTX | -0.004847 to 0.002647 | 0.775146 to 0.793335 | 0.345829 to 0.368532 |
| EDGE_EVA | 0.115107 to 0.138412 | 0.768433 to 0.793091 | 0.353045 to 0.372404 |
| EDGE_STA | 0.094575 to 0.116071 | 0.784058 to 0.785278 | 0.359380 to 0.364484 |

Ranges span only the three saved realizations, not confidence intervals. The observed novelty is computed relative to each corresponding fitting fold, so it permits naturally unseen forms rather than treating every observed token as known.


Both previous-ending models generate positive corrected association in EVA and canonical STA throughout the views, while CTX remains near zero. Every saved ending-model realization remains below its corresponding observed association. All new model pools still exceed the observed distinct-token fraction and novelty fraction in every view. Therefore the boundary change repairs part of one signature while leaving the joint model inadequate; no seed is a complete match.

The edge measure reuses E010's 100 within-locus right-edge permutations and its original namespace, preserving per-line edge marginals while breaking pairings and some length/position associations. That corrected MI is descriptive, not an unbiased universal estimator or causal effect. M2P and observed references are reused from E006/E010; their seeds differ from the new round, so seed numbers are not paired random interventions.

## Support, capacity and remaining confounds

Counts below refer to evaluated non-initial token beginnings whose complete candidate context was absent from fitting; those fall back exactly to CTX. The final column counts absent CTX contexts, which in turn fall back to M2P.

| View | Candidate | Missing candidate context / boundaries | Missing control context |
| --- | --- | ---: | ---: |
| ZL strict | EDGE_EVA | 39 / 5,000 | 2 |
| ZL strict | EDGE_STA | 52 / 5,000 | 2 |
| ZL split | EDGE_EVA | 71 / 9,828 | 0 |
| ZL split | EDGE_STA | 96 / 9,828 | 0 |
| ZL join | EDGE_EVA | 42 / 9,026 | 2 |
| ZL join | EDGE_STA | 58 / 9,026 | 2 |
| IT (all policies) | EDGE_EVA | 56 / 12,676 | 1 |
| IT (all policies) | EDGE_STA | 71 / 12,676 | 1 |

In strict ZL, CTX adds a nominal 456–480 parameters per fold; EDGE_EVA including CTX adds 2,976–3,144, and EDGE_STA adds 3,504–3,744. These are conditional-row upper bounds, not effective degrees of freedom. Full fold-by-fold counts and nonzero cells are in `capacity.csv`; no equal-capacity causal comparison is claimed. Positive smoothing, larger context inventories, representation choices and line-specific content remain parts of the implemented predictors.

Length bins cap at three and position roles are coarse. Improving beyond this particular control does not eliminate every length, location, hand, section or transcription explanation. E007's unsupported matched metadata design remains closed. Selection is adaptive development informed by E010 and existing literature; it is not an untouched validation/test result. Fixed supplied lengths remain a major limitation for eventual reading or segmentation.

## Verification and reproducibility

All 88 scientific tests pass. Independent verification reconstructs every new fitting table, all 278,864 token prediction rows, all 627,444 generated tokens character by character, 8,640 generation metric rows and 10,908 raw/permuted edge tables. It uses separate probability arithmetic, canonical interval packing, index-based permutations and the entropy identity, while retaining previously verified baseline counts. Saved M2P full-surface scores reproduce E006. Capacity, context support, paired differences and all fixed-score resampling ranges check, as do exact IT invariance and earlier frozen hashes.

Run time was 182.77 CPU seconds on the local machine; outputs with both figures are about 27.7 MB before small verification/report files. Exhaustive replay takes additional minutes. Core output refuses overwrites and checkpoints each view. `fit_counts.jsonl.gz`, `token_predictions.jsonl.gz`, `generated_loci.jsonl.gz`, the score CSVs and full edge tables preserve reproduction details and denominators.

One initial PNG write failed with a local file-write error; rerunning only the unsealed plot script succeeded. Both final figures were visually inspected. Numerical outputs/protocol were unchanged; no numerical deviation or outcome-driven retry. No GPU, Azure, new package or publication; raw sources and main holdouts remain preserved.

## Research interpretation and next decision

Observation: a fixed previous-ending predictor improves conditional scores on excluded training folios and partly restores a missing generated boundary signature. Inference: the tested model benefits from information across supplied token boundaries beyond the registered coarse length/position control. The inference concerns this representation and design, not a unique linguistic explanation or direct causal rule.

Boundary coupling and unit sensitivity are already in the primary literature reviewed in [E008](../literature/notes/E008_source_audit.md). We claim no generic novelty, no decipherment and no publishable breakthrough at this stage. The remaining reuse/novelty mismatch and uncertain historical interpretation are valuable constraints on subsequent work.

The next priority is the [E012 source-faithful comparator audit](../experiments/E012_design_brief.md). Existing [historical-control notes](../literature/notes/E004b_control_audit.md) record flattened exports, representation ambiguities and lost page/line boundaries. Recovering a structured primary source enables more defensible tests of abbreviation and ordinary-language alternatives. Main-holdout confirmation, independent image adjudication and a fuller novelty review remain ahead.
