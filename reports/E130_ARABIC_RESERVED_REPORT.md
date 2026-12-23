_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E130: Reserved Arabic book transport prediction fails in both views

2026-10-01. [Frozen contract](../experiments/E130_reserved_arabic_protocol_v1.md), [source/model/code registration](../data/metadata/E130_preregistration.json), [full summaries](../results/E130/v1/summary.json), [decision](../results/E130/v1/decision.json), [verification](../results/E130/v1/validation.json), exposure.

## Registered question and outcome

Do the sixteen unchanged E118 budget8192 models yield positive mean CTX-minus-EDGE gain on reserved Canon book2 in both qualified electronic views? **No: the registered prediction fails in both.** Every existing model has negative gain on its view's common256-window sample. No model refitting, parameter/feature change, editing-policy rescue or follow-up reference search occurred.

The target remains the next initial codepoint conditional on supplied adjacent capped lengths and four-word-window position. U uses initial counts, CTX adds supplied controls, and EDGE additionally uses the previous final codepoint. It is neither historical glyph modeling nor a reading of Voynich. Canon0.4.0 and its unresolved notation policy remain explicitly qualified; nothing upgrades it to a diplomatic medieval witness.

## Results and support

Each view has256 sampled windows,768 unique evaluation targets and12,288 model-target occurrences across sixteen overlapping training models. Repeated scoring of the same sample does not create sixteen independent book replications. The two views sample different eligible text; they are not paired interventions on editorial marks.

| View | Eligible pool windows | Sampled paragraphs | U loss | CTX loss | EDGE loss | Mean CTX minus EDGE | Positive models |
|---|---:|---:|---:|---:|---:|---:|---:|
| INCLUSIVE | 24160 | 183 | 3.650092 | 3.499119 | 3.554850 | -0.055731 | 0/16 |
| UNMARKED_PARAGRAPHS | 4149 | 144 | 3.713193 | 3.536920 | 3.577324 | -0.040404 | 0/16 |

All readiness gates pass. All evaluation targets are known in every model, so known-only gains equal the primary gains. All sampled controls and ending codepoints are seen during fitting; only0-2 inclusive and1-3 unmarked edge-context occurrences per model are unseen. Unknown targets or wholly unseen features therefore do not explain these observed signs by themselves.

The fixed-model gain ranges are[-0.109256,-0.003068] inclusive and[-0.075276,-0.013626] unmarked. Equal-paragraph mean gains across models are-0.064327 and-0.055882. These are descriptive sensitivity summaries of dependent models and paragraphs, not confidence intervals or population association estimates.


The E118 developmental8192 gain means were+0.037280 and-0.005879. The inclusive mean has changed sign on the reserved book; the unmarked mean remains negative and is more negative. Different evaluation windows and source/book composition prevent a matched causal comparison. The unchanged vocabulary varies across inclusive fitted models; alphabet sizes including UNK are32,33,34, versus32 for every unmarked model. Both views have zero unknown evaluation targets here.

## Interpretation and limits

Observation: full EDGE hurts this finite conditional prediction task throughout the fixed model set on reserved book2. Inference: the E118 larger-budget inclusive gain did not automatically transport to this book/sample. Hypotheses include source/book shift, word-formation and topic composition, finite estimation and representation; this experiment does not isolate any cause.

A negative predictive increment does not establish absent Arabic conditional association, random text or a false source language. The earlier conditional-reference result already demonstrates that raw gain and reference advantage answer different questions. Conversely, positive native E128 compact gain does not establish a native-versus-Arabic language distinction: features, fitted budgets, vocabularies, source grouping and evaluation tasks differ.

All original developmental failures and recovered gains remain preserved. Close same-book feature/budget/reference tuning. The next branch is a documentary reproducibility audit of the published Bax partial mapping, to determine what rules are actually fixed and testable; do not invent phonetic values to complete it.

## Exposure, correctness and preservation

Arabic book2 is now exposed for this registered statistical evaluation only; no drug-name/juniper search occurred. The selected source ledger contains817 paragraphs and98,130 source-whitespace chunks, preserving annotation flags, rejected chunks, runs, tails and offsets. Final26native test groups remain computationally closed; native18validation groups exposed by E128 remain exposed.

Thirty-four correctness tests pass. Independent replay checks original XML paragraph byte spans/hashes, inclusive text and annotation paths, all normalization/chunk/window rules, the single seeded sample in each view, all32 unchanged model count snapshots and24,576 original target predictions with73,728 integer-rational probabilities. All7,561 prior sealed artifact hashes pass. A compact-JSON prefilter mismatch was caught and repaired during prelock source-code inspection, before registration or book2 access; its original files and inspection record are preserved. Evaluation completed in6.6seconds; no job remains running.

## Plain-language explanation

We tested the existing Arabic models on a part of the medical work that had been reserved. The extra clue about a previous word's ending made prediction worse in both versions of the text, for every fixed model. Our prediction of an improvement failed.

This does not mean Arabic lacks patterns or that Voynich cannot be Arabic. The model already knew every target letter here, but relationships learned from other books still did not help on this one. That shows why a successful training or development result needs a fair test on new material.

We will keep this failure and stop tuning this particular control test. Next we will inspect the exact rules of the published partial Voynich reading behind the juniper clue. The aim is to find out which parts can be tested consistently and which remain guesses, without assigning new sounds ourselves. The final manuscript test pages stay reserved.
