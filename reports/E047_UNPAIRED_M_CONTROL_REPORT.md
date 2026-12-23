# E047 — Partner-free m-ending specificity control

Completed and independently verified 2026-09-22. Adaptive training-folio development comparison; no heldout confirmation.

## Plain-language explanation

We asked whether the prediction gains require treating m as a partner of r, l or iin. The new control simply makes m-ending words more or less likely depending on line position, without naming another ending. It uses the same character model and the same number of fitted choice probabilities as the earlier pair models.

The simpler control improves average prediction, but only three of five development folds improve over its position-blind version. That misses the rule we fixed before running. The r/m model still wins by a small amount when every folio receives equal weight, but its advantage is not consistent enough across both transcriptions to pass the pair-specific criterion. When words are pooled by their character counts instead, the simpler control wins.

This sensitivity matters: a slightly better prediction score is not a dependable way to identify what m stands for. Neither side won the full registered comparison. We will preserve these negative results, close this sequence of terminal-model variants, and assemble a reproducible research-paper draft explaining what the evidence does and does not establish.

## Model and normalization

The two new densities M_GLOBAL and M_LINE reuse all ten frozen E046 baseline Q snapshots. Their target category contains all strings of at least two characters ending in m; every other nonempty string is its complement. The one-character m belongs to the complement. First-position words remain Q. All other words can change, unlike a pair model that changes only its selected endpoints.

The target category has infinitely many possible words. Its Q probability was computed with a625-state absorbing system over two-character contexts, with initial/one-character steps handled separately. Each category is rescaled proportionally to its fitted probability; the two masses still sum to1. No evaluation word estimates the normalizer, no word-length cutoff approximates it without bounds, and no character model is refitted. GLOBAL and LINE use the same0.5/20 smoothing and1/3 nominal probability rows as E046. Equal nominal capacity does not make their affected-word scope or assumptions identical.

## Registered outcomes

Positive gains below favor the destination model. Units are bits per original character, averaged equally across43 physical training folios.

| Contrast | ZL mean gain | IT mean gain | Positive folds ZL / IT |
|---|---:|---:|---:|
| Q->M_GLOBAL | -0.000068580 | -0.000086840 | 2/5 / 2/5 |
| Q->M_LINE | 0.004024330 | 0.004155193 | 3/5 / 3/5 |
| M_GLOBAL->M_LINE | 0.004092910 | 0.004242033 | 3/5 / 3/5 |
| RM_LINE->M_LINE | -0.001726561 | -0.001485849 | 1/5 / 2/5 |
| LM_LINE->M_LINE | 0.000148582 | 0.000118470 | 3/5 / 3/5 |
| IIN_M_LINE->M_LINE | 0.003677289 | 0.003537361 | 4/5 / 4/5 |

The general-layout criterion fails: M_LINE beats Q and M_GLOBAL on both means but has only3/5 positive layout folds, below4/5. Both witnesses have negative layout folds1 and2. No pair-specific criterion passes: r/m beats M_LINE on both means but only4/5 ZL and3/5 IT folds; l/m and iin/m do not beat its mean. Generic dominance also fails because M_LINE does not beat every pair. These are prespecified development criteria, not statistical significance tests or declarations of equivalence.

## Averaging changes the apparent preference

| Witness | Equal-folio r/m advantage over M_LINE | Character-weighted M_LINE advantage over r/m | Total M_LINE bits saved over r/m |
|---|---:|---:|---:|
| ZL | 0.001726561 | 0.000543812 | 16.054420 |
| IT | 0.001485849 | 0.000876702 | 25.876734 |

The primary equal-folio result remains primary; we do not switch it after seeing the secondary score. The secondary pooled score shows why a model winner is fragile: heavily and lightly represented folios have different influence. This is a direct aggregation reversal from the registered outputs, not a new refit, bootstrap or change to the sample. Neither aggregation identifies the manuscript mechanism.

Compared with r/m LINE, M_LINE saves64.68/79.43 bits on the141/147 nonfirst m-category words, while losing48.63/53.55 bits on the4,827/4,876 complement words. The total is positive even though the equal-folio mean favors r/m. All679 first words per witness remain exactly unchanged. Category contributions therefore expose a real tradeoff rather than an across-the-board improvement.

M_GLOBAL slightly worsens equal-folio mean scores despite positive pooled saved bits. Negative folios are retained: Q-to-M_LINE worsens21/43 ZL and23/43 IT folios; the layout-only M_GLOBAL-to-M_LINE contrast worsens21/43 and20/43. No negative fold, witness or denominator was discarded.

## Independent numerical and scientific verification

All10 normalizers were independently bounded by forward probability propagation. The largest unabsorbed probability was9.2e-14, after at most63 iterations. Every dense-solve mass falls inside its independently computed interval within the frozen numerical tolerance, and total absorption plus survival conserves probability. These are numerical error bounds, not confidence intervals.

The verifier reconstructed all11,349 original Q probability vectors, all11,349 new scores and every fitting-category count/aggregate, with413,860 numerical checks. Twenty-four scientific tests pass. All1419 prior unique artifact hashes remain intact. The initial result file keeps its pending-independent-bounds status from creation; validation.json and forward_bounds.json record the subsequent passed verification without overwriting that result.

The native run took2.75 seconds and saved about5.99MB before its summary. There was no numerical failure, new dependency, GPU/Azure resource, corpus edit or active process. Main validation/test text remained unused.

## Interpretation and next step

Observation: line position helps several normalized word densities; the partner-free control and r/m density trade off performance across word categories and folio weighting. Inference: these small adaptive prediction differences do not robustly select a partner for m. This does not prove that all models are equivalent or that no specific relationship exists. H009 allography and H003 contraction remain unresolved; H010/H011 remain unsupported by these experiments.

Close this terminal-predictor expansion rather than tune thresholds, weights or smoothing to obtain a preferred family. E048 will assemble a reproducible internal methods-paper draft from the frozen evidence: source-preserving positional studies, bounded handwriting checks, published-generator tracing/interventions, normalized alternative densities and the partner-free negative specificity test. Clearly separate established prior art from project contributions, retain novelty/source-access/independent-review limitations, and do not publish without authorization.

Artifacts: [protocol](../experiments/E047_unpaired_m_protocol_v1.md), results, independent probability bounds, [validation](../results/E047/v1/validation.json), [next design](../experiments/E048_design_brief.md).
