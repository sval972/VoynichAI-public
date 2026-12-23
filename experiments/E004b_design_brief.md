# E004b design brief: comparable entropy before mechanism selection

Created after E004a on 2026-09-19. Status: design brief, NOT a frozen protocol and NOT executed. E004a succeeded on two cleaned Casebook exports; this document identifies the next decisions to freeze before new numeric results.

## Question

Which measured regularities survive matching finite sample size, units, token-boundary policy and text continuity? The purpose is to separate measurement/sample artifacts from model inadequacy before ranking historical explanations.

## Inputs and source work

- ZL/IT training data only, native witnesses kept separate; report strict/split/join results together. Do not choose the most favorable policy. No speculative EVA-to-glyph mapping.
- Retain the two pinned Casebook exports as a tested reference pair, with their late-sixteenth-century context explicit. Verify the original edition/provenance and whether normalized versus diplomatic changes isolate abbreviation; assume they do not until demonstrated.
- Inventory the pinned historical corpus for at least one documented medieval Latin comparator and a genuinely source-linked abbreviated/expanded or facsimile/diplomatic pair. Audit cleaning conventions, dates, combining codepoints, corpus size, alignment and rights before loading them. Do not assume the upstream Corpora and R-cleaned exports are identical for every source: only the two Casebook files have been checked.
- Repository corpora contain no reliable physical-line preservation for the initial controls. Therefore, their entropy may be compared after an explicit continuity rule, but their fabricated line endings must not serve as historical layout evidence.

## Decisions required in the prospective protocol

1. Define continuity segments. Never create adjacent character pairs across an excluded Voynich locus, page break or drawing intrusion by concatenating retained material. State how certain/uncertain spaces, line endings and interior-versus-boundary n-grams are represented. Keep a within-token view separate from a space-inclusive view.
2. Choose fixed sample sizes and a fixed resampling scheme from structural availability before reading new entropy outcomes. Match effective unigram/bigram/trigram counts or explicitly report unavoidable mismatches; equal token counts alone do not match n-gram bias. Draw within genuine contiguous segments, preserving document provenance. Overlapping resamples are not independent texts.
3. Report the reference H2-H1 estimator and the paired-context diagnostic under distinct names. Include a finite-sample bias diagnostic and no claim that raw plug-in differences establish a language family.
4. Use both source-controlled historical views, documenting every normalization. Unicode codepoints, EVA characters and recovered glyphs are not equivalent units. A cross-script match is provisional without a sourced unit mapping.
5. Include exact bijective substitution as an invariance control and a fixed reversible expansion as a unit-change demonstration. Add bounded IID/Markov/copy-mutate controls, keeping parameters, seed sets and tuning budgets explicit. Construction controls are not claimed historical mechanisms.
6. Define several joint observables before model fitting: entropy, token-length distribution and vocabulary/repetition statistics initially; edge/layout effects only where physical-line comparability is defensible. Do not train a model on an observable and call matching that same observable a prediction.
7. Freeze outcome tables, comparisons and stopping rules. Use training data to develop this diagnostic, then write a separate validation protocol for a limited set of executable models. Keep validation/test sealed meanwhile.

## Completion gate and subsequent work

E004b is complete when the fixed comparison runs reproducibly, includes all declared views/controls and documents remaining comparability defects. Failure to distinguish mechanisms is a valid outcome. Only then consider a small frozen mechanism tournament; reject individual implementations, not unlimited cipher/language families.

In parallel with that research sequence, expand the image audit with a reviewer who has not seen the numeric rankings, a gap-measurement protocol and paragraph/line annotations. Our six unblinded unresolved candidates provide examples, not training labels or error-rate estimates. A paper requires a robust result beyond known effects and a novelty review; current reports remain internal technical reports.

Compute target: local CPU minutes for the first fixed diagnostic. Notify the user before larger runs. No current need for GPU training, database hosting or Azure provisioning.
