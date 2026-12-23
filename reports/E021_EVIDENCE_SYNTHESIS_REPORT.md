# E021: what the evidence supports and where to go next

Completed 2026-09-19. [Protocol](../experiments/E021_synthesis_protocol_v1.md), exact claim evidence, [primary-source/access audit](../literature/notes/E021_prior_art_audit.md). This is an internal synthesis, not a new statistical study or submission-ready paper.

## Plain-language explanation

We now have a reliable way to measure several patterns in the manuscript, but a good prediction model is not a reading system. The model can learn that certain endings tend to precede certain beginnings without knowing what any word means.

Two lessons are especially useful. First, the same historical text can appear above or below a scrambled comparison depending on exactly what we preserve when scrambling. Second, giving models equal amounts of text does not make their tasks equally difficult: larger alphabets leave more combinations to learn. These are reasons to be precise about what a numerical result means.

Our attempt to add a second structured historical source produced too little usable consecutive text under the declared rules. We are keeping that failure, rather than changing the rules until the source gives the result we want.

The next useful question is whether neighboring Voynich words resemble one another beyond their already-known first characters, last characters and lengths. We can exchange words only with alternatives that preserve those features and ask what additional pattern disappears. This would help identify what a future explanation must reproduce. A positive result would still not prove copying or reveal a translation.

## Claim, evidence and limit matrix

| Claim | Sealed evidence | Appropriate interpretation | Limit / prior-art position |
|---|---|---|---|
| Predictors benefit from within-token history and position | [E005](E005_PREDICTION_REPORT.md), [E006](E006_JOINT_MODELS_REPORT.md) | A compact conditional baseline | Supplied lengths; no space/stopping model or semantics. General predictability is established prior work. |
| Fixed symbol grouping changes some position/length descriptions | [E008](E008_UNIT_SENSITIVITY_REPORT.md), [E009](E009_SURFACE_MODELS_REPORT.md) | Representation sensitivity; compare normalized probabilities of identical surface strings | Reversible mappings are existing tooling; no discovered alphabet. Two fixed alternatives lose to M2P. |
| Previous endings help native beginning prediction | [E011](E011_BOUNDARY_MODELS_REPORT.md), [E017](E017_MATCHED_PREDICTION_REPORT.md) | Retain the fixed EDGE baseline | Known broad phenomenon; improvement is a specified model result. Individual folds/samples can lose. |
| Selected explicit abbreviation expansions change statistics | [E013](E013_ABBREVIATION_INTERVENTION_REPORT.md), [E014](E014_VARIANT_PLACEMENT_REPORT.md) | Within-edition matched evidence with retained exclusions | One source; many reassignment pairs immutable; neither a Voynich cause nor a universal shorthand effect. |
| Reference scope can reverse the historical contrast's sign | [E016](E016_REFERENCE_SCOPE_REPORT.md) | A directly checked measurement sensitivity on identical observations | General reference dependence is established; source-specific magnitude is a possible methods example, not certified novelty. |
| Fixed-budget native and historical predictive gains differ | [E017](E017_MATCHED_PREDICTION_REPORT.md) | Bounded cross-source comparison with synthetic calibration | Alphabets, features, capacity and approximation errors unmatched; not a ranking of true dependence or languages. |
| Broader historical corpus preparation has failed support so far | [E018](E018_SOURCE_PROVENANCE_REPORT.md), [E019](E019_CASEBOOKS_INVENTORY_REPORT.md), [E020](E020_PAIRED_READINGS_REPORT.md) | Provenance and source-policy limits documented | Casebooks is not generally unusable; no comparative predictor was fit to its extracted windows. |
| A decipherment or publication novelty is established | None | **Unsupported** | No recovered meanings, unseen translations or external validation. |

## Exact numerical anchors

At 256 windows, the historical abbreviated/codepoint raw-minus-reference mean is -0.033405 for WINDOW, -0.032609 for SEGMENT, +0.014017 for GROUP and +0.030634 for POOLED. These reuse identical observations. They answer different conditional questions; a negative contrast is not negative mutual information.

At 512 fitting windows, fixed CTX-minus-EDGE gains are +0.096903 bits/boundary for ZL strict EVA and +0.059232 for its STA representation; the latter's fold 2 mean is -0.033460. Historical abbreviated gains are -0.064840 (codepoints) and -0.050067 (mark groups); expanded codepoint gain is -0.088262. These are repeated development-sample means, not population confidence intervals. E017's synthetic independence controls show why a worse gain need not mean weaker true structure.

E020 retains 1,072 eligible paired positions, 99 changed, but only 23 four-word windows in 18 groups. All three support gates fail. Correct implementation and sufficient scientific support are separate requirements. The linked claim file copies exact values with JSON selectors and source hashes; no manuscript statistics were recomputed for E021.

## Research decision

| Candidate next step | Decision and reason |
|---|---|
| Restricted native token reassignment | **First:** tests structure left unexplained by fixed ends/lengths while preserving token inventory and avoiding another fitted context search. Training-only, short CPU work, outcome-independent support audit. |
| Casebooks boundary-policy study | Defer: worthwhile extraction-method question, but should be source-grounded and newly declared; E020 has exposed severe continuity selection. |
| Acquire thousands more Casebooks cases | Defer: multiplying file count before resolving policy/role issues could multiply work without adequate usable runs. No support projection is asserted from 256 files. |
| Increase predictor depth or tune smoothing | Defer: current question is explanatory sufficiency, and E017 already exposes finite-budget penalties. |
| Independent image annotation | Remains valuable; requires an auditable blinded design and genuinely separate review, which current unblinded image notes do not provide. |
| Confirm on main validation/test | Premature: freeze the eventual explanatory claim and model family first. Development results remain adaptive research. |

The proposed restricted reference holds each token position's first unit, last unit and exact unit length fixed, and reassigns complete tokens among matching positions within a physical folio. This preserves inventory, within-token counts, lengths, and every boundary's edge pair exactly. A stricter within-locus version assesses whether folio-wide mixing alone creates the result. Check the number of positions and pairs that can actually change before interpreting outcomes; many short or unique forms may be fixed.

Primary candidate outcome is the fraction of adjacent pairs with Levenshtein distance at most one; exact repeats and distance exactly one should be separated to avoid conflating repetition with modification. Report counts, effect sizes and reference ranges per group and view. Exact design, calibration controls, support minima, seeds and stopping rules must be frozen in E022 before any calculation. This is a conditional exchangeability diagnostic, not a reconstruction of the original writing process or a new generator.

## Paper readiness

An internal [methods-paper outline](../papers/E021_METHODS_OUTLINE.md) is now available. Its strongest coherent topic is the dependence of boundary-statistic interpretations on representations, reference distributions and finite predictive budgets, illustrated with source-preserving controls. It should not be sold as decipherment or as a discovery that token edges matter.

Still missing: a complete novelty audit and correct closest-work artifact package, stronger historical breadth, a frozen confirmatory evaluation or explicit development-only scope, an independently reviewable release with source-rights resolution, and human scholarly review. Independent software replay reduces arithmetic/parser risk but does not remove shared design assumptions, adaptive question selection, transcription errors or historical uncertainty. No paper has been submitted, published or sent to researchers.

## Preservation and verification

E020 and older hashes were checked, all new source bytes pinned, numerical selectors checked against sealed results, and document links checked. No new analysis code, scientific-test count, GPU/Azure job, corpus download or project holdout computation. The 404 on the requested pinned reproduction driver is retained as an access limitation; no conclusion about the paper's numerical validity is drawn from it. Full particulars and remaining literature tasks are in the primary-source note.
