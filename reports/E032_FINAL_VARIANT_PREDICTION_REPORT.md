_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E032 — Line position improves original r/m spelling prediction

2026-09-20. Completed registered development study; no decipherment, language identification, allograph identity or publication novelty claimed.

## Plain-language explanation

We tested whether the last position on a line helps predict which of two manuscript signs is written. The labels **r** and **m** are transcription labels, not sounds we have decoded. A “base” here is simply the letters before that final sign; it is not an established word root.

The model learned from some training folios and predicted the original spellings on other training folios. It kept both signs and paid a prediction cost whenever it favored the wrong one. We compared the existing character model, a general r/m preference, a preference for each preceding-letter sequence, that sequence plus line position, and that sequence plus a paragraph marker.

**The line-aware model did better on average in both transcriptions and in all five development folds.** The result survived the predefined spacing and character-unit checks. This is useful progress: a layout clue helps predict recurring spellings beyond the preceding letters alone.

**The gain is small, and there are real exceptions.** Compared with the preceding-letters-only model, the line-aware model saved about 28–32 bits across roughly 780 eligible r/m endings per transcription. Bits measure prediction cost; this is not a count of translated words. Some individual folios became less predictable. The same folio group, f24, was the clearest negative case in both readings.

This does not tell us whether the two signs are forms of one letter, different letters, abbreviations or decorative line endings. It does not favor Hebrew or verify the juniper proposal. The next step is to inspect a fixed sample of original manuscript images, including failures and neutral cases, before assigning an interpretation. No GPU, long training run or Azure service was needed.

## Registered question and data

The [frozen protocol](../experiments/E032_prediction_protocol_v1.md) and [timestamped registration](../data/metadata/E032_preregistration.json) precede every new prediction outcome. E030 records and exact cohort membership are unchanged. Primary strict witness-matched material comprises 679 loci / 43 physical training groups per transcription. ZL has 5,647 tokens / 29,522 EVA characters; IT has 5,702 / 29,516. Two ZL matched spacing sensitivities retain 1,211 loci / 45 physical groups. IT spacing policies were previously identical and were not duplicated.

Each of the four cohorts has ALL_EVA and STA_STANDALONE intervention panels: eight configurations. Every original token is scored, including first tokens, single-character tokens and non-r/m endings; the latter remain unchanged when realized. Only length>=2 interior/last tokens permit final-character redistribution. The standalone mask checks both hypothetical endings and depends on the preceding string, not the observed final choice. This representation check is not a historical alphabet claim.

All fits use four of the existing five physical-folio development folds; evaluation uses the fifth. No shared physical group enters both sides of a fold. No E031 variable-context membership selects evaluation. Its 13-folio readiness support is therefore not E032’s 43-folio evaluation denominator. These folds have been reused throughout research: this is adaptive development evidence, not fresh confirmation. The correlated witnesses are not independent replications. Main validation/test text remains computationally unused; earlier public-literature exposure remains in its ledger.

## Models and probability accounting

M2P is the unchanged E006 character component with the fixed 25-symbol alphabet, unigram pseudocount 0.5 and backoff strength 20. It uses two preceding characters and within-token position. No lexical mixture or model search was used. GLOBAL uses a smoothed overall m share; BASE shrinks each full preceding-letter sequence toward GLOBAL; LINE and MARKER shrink base-by-context counts toward BASE, all at strength 20. MARKER uses the locus paragraph-end flag; unmarked means unknown, not confirmed paragraph interior.

For the final character, the combined baseline probability of r and m is kept fixed. Only its division changes: r gets s(1−q), m gets sq. All other symbols and earlier characters retain their probabilities. Every positive-length original-string distribution therefore remains normalized conditional on supplied length and layout. Exhaustive small-alphabet tests include masks that change with the prefix. This is not a model of word lengths, spaces, stopping, sounds or meaning.

An unseen base falls back to the global rate. LINE and MARKER therefore equal BASE on those cases. This version deliberately tests recurring base-specific spelling choices across folios; it cannot test transfer of a generic line rule to new bases. Fitting snapshots retain all counts and capacity diagnostics. LINE and MARKER have the same theoretical binary-context capacity, but realized observed cell counts differ. Predictive scores are not complexity-adjusted marginal likelihood or MDL estimates.

## Primary and sensitivity results

Primary metric: mean bits per original character, giving each physical folio equal weight. Positive gains below favor LINE. “Per 1,000 chars” makes the small scale visible; it is not a percentage of decipherment.

| Cohort / intervention panel | Tokens | Eligible r/m events | Unseen bases among events | LINE gain vs BASE / 1,000 chars | vs M2P | vs MARKER | Positive folds vs BASE |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL strict / EVA | 5,647 | 782 | 190 | 0.8470 | 1.6674 | 0.7897 | 5/5 |
| ZL strict / standalone | 5,647 | 722 | 159 | 0.8471 | 1.8617 | 0.7718 | 5/5 |
| IT strict / EVA | 5,702 | 784 | 184 | 1.0309 | 1.1873 | 1.0138 | 5/5 |
| IT strict / standalone | 5,702 | 727 | 157 | 1.0288 | 1.3419 | 0.9968 | 5/5 |
| ZL split / EVA | 11,027 | 1,589 | 297 | 1.5548 | 1.7117 | 1.3353 | 5/5 |
| ZL split / standalone | 11,027 | 1,447 | 243 | 1.5248 | 1.8421 | 1.3101 | 5/5 |
| ZL join / EVA | 10,237 | 1,444 | 342 | 1.2499 | 1.3590 | 1.0692 | 5/5 |
| ZL join / standalone | 10,237 | 1,321 | 289 | 1.2219 | 1.4889 | 1.0460 | 5/5 |

The registered bounded-development criteria pass in both primary ALL_EVA witnesses: LINE improves the equal-folio mean over BASE, M2P and MARKER, and improves over BASE in at least four folds (observed: five). Every sensitivity also has positive mean gains against those alternatives and five positive folds. These practical decision gates are not p-values, posterior confidence or proof of allography.


### All five fixed models, primary ALL_EVA

| Witness | M2P | GLOBAL | BASE | LINE | MARKER |
|---|---:|---:|---:|---:|---:|
| ZL | 1.849717066 | 1.849188968 | 1.848896678 | 1.848049661 | 1.848839357 |
| IT | 1.852339220 | 1.852522091 | 1.852182813 | 1.851151875 | 1.852165681 |

The simple global r/m replacement actually worsens IT versus M2P, so arbitrary redistribution is not automatically beneficial. LINE’s whole-text improvement over M2P is about 0.09% ZL and 0.064% IT of the mean prediction cost. This is a small structural improvement, not language-model fluency or reading accuracy.

### Every fold and negative folios

| Primary panel | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Improved / worse / tied folios |
|---|---:|---:|---:|---:|---:|---|
| ZL / ALL_EVA | 1.0388 | 0.9548 | 0.0523 | 1.6713 | 0.6234 | 37 / 3 / 3 |
| ZL / STA_STANDALONE | 1.0102 | 0.9627 | 0.0635 | 1.7175 | 0.6170 | 36 / 4 / 3 |
| IT / ALL_EVA | 1.2289 | 1.3676 | 0.1086 | 1.6947 | 0.8397 | 37 / 4 / 2 |
| IT / STA_STANDALONE | 1.2040 | 1.3703 | 0.1151 | 1.7361 | 0.8276 | 37 / 4 / 2 |

Fold labels in the JSON/table are 0–4; the figure displays them as 1–5. Fold 2 is weak but positive. No negative fold is suppressed. Individual-folio exceptions remain in every result table. Ties in the table use an absolute 1e-12 bits/character display tolerance.

| Primary panel | Folios with worse LINE than BASE (gain in bits / 1,000 chars) |
|---|---|
| ZL / ALL_EVA | f24: -4.0644, f26: -0.3627, f88: -3.8599 |
| ZL / STA_STANDALONE | f24: -4.1032, f26: -0.4425, f43: -0.0564, f88: -3.8649 |
| IT / ALL_EVA | f24: -4.0175, f26: -0.3265, f36: -0.1655, f88: -2.6616 |
| IT / STA_STANDALONE | f24: -4.0587, f26: -0.4110, f36: -0.1554, f88: -2.6960 |

f24 is consistently the worst primary folio group (about −4.02 to −4.10 bits per 1,000 characters). This is a diagnostic follow-up target, not justification for removing a folio or correcting its transcription to fit the model.

### Event-level and occurrence-weighted checks

| Primary ALL_EVA | BASE→LINE total bits saved | Bits per eligible r/m event | M2P→LINE total bits saved | Weighted M2P bits/char | Weighted LINE bits/char |
|---|---:|---:|---:|---:|---:|
| ZL | 28.137222 | 0.035981 | 41.526622 | 1.703565809 | 1.702159176 |
| IT | 31.731196 | 0.040473 | 36.906826 | 1.702956169 | 1.701705768 |

Approximately 24% of primary ALL_EVA r/m events have bases absent from the fitting choice vocabulary (ZL 190/782, IT 184/784). Their LINE-versus-BASE gain is exactly zero by design. The entire observed positional gain comes from fitting-seen bases; this limitation is retained rather than repaired with another backoff model. The full result also contains each panel’s seen/unseen gains and line/paragraph ending cells.

### All intervention exclusions

These masks restrict the intervention, not evaluation: every listed token still gets its unchanged M2P probability where excluded. Reason counts can overlap.

| Cohort / panel | Intervention-eligible tokens | Excluded tokens | Reasons (overlapping counts) |
|---|---:|---:|---|
| ZL / strict-v1 / witness_matched / ALL_EVA | 4916 | 731 | first_or_only_position: 679, empty_base: 53 |
| ZL / strict-v1 / witness_matched / STA_STANDALONE | 4050 | 1597 | first_or_only_position: 679, incompatible_units: 1048, empty_base: 53 |
| IT / strict-v1 / witness_matched / ALL_EVA | 4980 | 722 | first_or_only_position: 679, empty_base: 46 |
| IT / strict-v1 / witness_matched / STA_STANDALONE | 4106 | 1596 | first_or_only_position: 679, incompatible_units: 1050, empty_base: 46 |
| ZL / uncertain-split-v1 / spacing_matched / ALL_EVA | 9538 | 1489 | first_or_only_position: 1211, empty_base: 298 |
| ZL / uncertain-split-v1 / spacing_matched / STA_STANDALONE | 7851 | 3176 | first_or_only_position: 1211, incompatible_units: 1994, empty_base: 298 |
| ZL / uncertain-join-v1 / spacing_matched / ALL_EVA | 8933 | 1304 | first_or_only_position: 1211, empty_base: 95 |
| ZL / uncertain-join-v1 / spacing_matched / STA_STANDALONE | 7322 | 2915 | first_or_only_position: 1211, incompatible_units: 1929, empty_base: 95 |

## What this changes—and what remains unresolved

Observation: a fixed line-conditioned choice model predicts the original r/m spellings better than the frozen alternatives across the registered training development comparisons. Inference: line position carries repeatable predictive information for some recurring preceding-letter sequences. Hypothesis H009’s predictive prerequisite gains support; shared underlying letter identity remains unresolved.

Distinct letters or suffixes, abbreviations, line-end flourishes, transcription conventions and template mechanisms remain alternatives. Predictive covariates are not causal controls. No per-folio effect was fitted, and the model comparison does not reopen E007’s unsupported hand/section causal comparison. The failed E031 paragraph-stratified readiness sensitivity remains a failure; MARKER scoring does not erase it. Known-length evaluation and repeated fold use limit generalization. H010/H011 receive no direct evidence and no percentage of decipherment is justified.

Next: [E033 image/source audit design](../experiments/E033_design_brief.md), not yet frozen or run. Freeze case selection before new image inspection, include f24 and other negative cases plus a score-independent comparison panel, and retain uncertainty. A favorable image review alone would still not establish a sound. Defer broader model alterations to new protocols. E029 generator lineage remains preserved/deferred.

## Scientific verification, resources and preserved artifacts

All 27 relevant tests passed before native fitting, including exhaustive normalization, exact probability preservation, synthetic positive/null controls, hand-calculated backoff and evaluation-mutation isolation. The separate verifier rebuilt all fitting snapshots, 4,279 source/base compatibility checks, 65,226 scored token-panel rows, 338,872 observed baseline character probabilities, 65,226 full final distributions and 326,130 model losses, plus every aggregate and decision. Across 3,414,363 numeric comparisons, maximum absolute discrepancy was 7.11e-15. It does not import the new scorer or fitted model classes.

Native run: 17.65 seconds CPU; independent verification: 18.10 seconds. Core files: 13,356,649 bytes before validation/figures/report. Twenty fitting snapshots and twenty score files preserve every cohort/fold and both panels. 417 prior unique hash entries passed. No native run or verifier failure, protocol deviation, new source, GPU/Azure use or main-holdout computation. A plotting command had a shell-quoting parse error before execution; a safely quoted rerun succeeded. The first plot is retained; a second layout moves legend text away from bars. Both are identical data. Final figure visually inspected.

Primary evidence: results and all per-folio/fold summaries, [independent validation](../results/E032/v1/validation.json), preflight tests. Source/fit/score hashes are in started.json/results.json; the final report seal pins reports, code, tests, protocol, figures and evidence. Prior work stays unchanged.

Reproduction into a fresh directory:

```powershell
python -m unittest tests.test_final_variant_prediction tests.test_joint_models tests.test_atomic_units -v
python tools/run_final_variant_prediction.py --output results/E032/reproduction
python tools/verify_final_variant_prediction.py --output results/E032/reproduction
```

The runner refuses to overwrite existing or partial runs. No sealed earlier experiment or verifier needs to be rerun.
