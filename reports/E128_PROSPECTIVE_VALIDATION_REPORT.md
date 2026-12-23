_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E128: Fixed boundary diagnostic succeeds on reserved manuscript groups

2026-10-01. [Frozen scientific contract](../experiments/E127_prospective_validation_protocol_v1.md), [execution registration](../data/metadata/E128_preregistration.json), decision, complete summaries, independent verification, exposure ledger.

## Question and result

Does the existing compact q/y diagnostic transport to project-reserved text when every model, source, eligibility rule and endpoint is frozen? **Yes, within the registered scope:** pooled CTX-minus-QY loss gain is positive in all four configurations. All readiness thresholds pass. This is prospective validation of an extensively developed structural diagnostic, not decipherment, a new discovery of q/y dependence, a language identification or a causal explanation.

The target is the next word's initial transcription unit, supplied adjacent word lengths capped at three and position within a nonoverlapping four-word window. CTX uses those controls. QY adjusts only the q-event probability according to whether the preceding word ends in y; all non-q probabilities retain their relative proportions. EDGE additionally uses the complete preceding final unit. EVA/STA labels have no accepted sound value. Training models were fitted once on all pre-existing strict training windows; no validation tuning occurred.

## Registered primary endpoint

Losses and gains are bits per target; smaller loss and positive gain favor the added feature. Unknown targets remain in the primary endpoint.

| Configuration | Targets | CTX loss | QY loss | EDGE loss | CTX minus QY |
| --- | ---: | ---: | ---: | ---: | ---: |
| IT_EVA | 3594 | 2.913613 | 2.860511 | 2.781045 | 0.053102 |
| IT_STA | 3594 | 3.086290 | 3.039602 | 3.009394 | 0.046688 |
| ZL_EVA | 1377 | 2.860453 | 2.807518 | 2.742478 | 0.052935 |
| ZL_STA | 1377 | 3.120087 | 3.071836 | 3.049812 | 0.048251 |

IT supplies 1,198 windows and ZL 459, each represented twice in EVA/STA. Their three boundaries yield 9,942 representation-specific scores across 3,314 representation-specific windows. These are dependent views, not 9,942 independent manuscript observations. The result is not a matched-budget comparison with development draws or Arabic control curves.

Known-only compact gains are 0.053071,0.046648,0.052935,0.048251 in the table's order. Unknown counts are respectively 1,2,0,0. No unknown exclusion rescues the outcome.

## Registered secondary heterogeneity

| Configuration | Currier code | Targets | CTX minus QY | QY minus EDGE |
| --- | --- | ---: | ---: | ---: |
| IT_EVA | A | 900 | 0.028060 | 0.021745 |
| IT_EVA | B | 2694 | 0.061468 | 0.098749 |
| IT_STA | A | 900 | 0.027126 | -0.059192 |
| IT_STA | B | 2694 | 0.053224 | 0.060075 |
| ZL_EVA | A | 399 | 0.033600 | 0.035902 |
| ZL_EVA | B | 978 | 0.060823 | 0.076928 |
| ZL_STA | A | 399 | 0.032997 | -0.040870 |
| ZL_STA | B | 978 | 0.054475 | 0.047683 |

The compact feature gains in both A and B strata in all four views. The full model's added value reverses in the STA A stratum for both witnesses, despite its positive pooled increment. Full EDGE also has negative increments in several raw I-coded strata, including H and P in both STA witnesses. These registered summaries warn against a universal full-model claim; they do not establish that manuscript language, topic, scribal practice or transcription causes the difference. Metadata categories overlap source and physical-group composition. Unrepresented categories remain unavailable.

| Configuration | Equal-group mean compact gain | Positive groups | Unknown targets |
| --- | ---: | ---: | ---: |
| IT_EVA | 0.034628 | 14/18 | 1 |
| IT_STA | 0.031826 | 13/18 | 2 |
| ZL_EVA | 0.039317 | 14/18 | 0 |
| ZL_STA | 0.036317 | 14/18 | 0 |

Not every folio improves. Both pooled and equal-group fixed-score resampling ranges remain positive in all views, but the 2,000 bootstrap draws per configuration are conditional descriptive summaries, not calibrated population confidence intervals or independent confirmations. Full exact group/context/joint-cell ledgers and unseen-control counts are retained in the linked summaries.


## Exposure and verification


Independent verification matches 1,018 selected eligible loci to the locked QA ledger and original physical source offsets, replays all windows/targets, recomputes 29,826 exact rational target probabilities, checks 460 full distributions and all registered summaries/bootstrap draws, and verifies 7,501 prior sealed artifact hashes. No scientific or code change followed evaluation. No job remains running.

## Interpretation and next step

Observation: a compact previously developed predictive relation generalizes within this reserved subset. Inference: its training success cannot be attributed solely to those training pages. Hypotheses about grammar, encoding, allography, copying or layout remain unresolved. Speculation about Hebrew/Arabic or juniper receives no new semantic support from this experiment.

Add this result as a separate companion to the preserved methods manuscript, with explicit prior-art and exposure limits. Then register a fixed, qualified Arabic book2 control evaluation using already fitted E118 models and unchanged views; do not search reserved drug names or tune models against these results. Native final test stays reserved for a stronger future mechanism or coherent reading. [Next design](../experiments/E129_design_brief.md).

## Plain-language explanation

We taught the model a small rule using the training pages: the ending of one word changes the chance of a particular sign starting the next word. We then locked the rule and tested it once on eighteen reserved page groups. It helped in all four ways we represent the text.

That is progress: the pattern works beyond the pages where we developed it. The improvement is modest, and some individual pages do not benefit. A larger model also struggles with one subgroup, so more complexity does not always help.

The model is predicting transcription signs using word lengths and position that we supply. It is not reading sounds, identifying Hebrew, or translating sentences. Next we will record this result for the methods paper and test the unchanged control method on a reserved part of a known Arabic work. That comparison helps us understand what the statistical pattern can and cannot tell us.
