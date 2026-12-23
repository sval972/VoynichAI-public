# E080 - Internal decoder-control manuscript and readiness audit

Completed2026-09-24. Evidence synthesis and documentary review only; no new corpus calculation.

## Plain-language explanation

We now have a readable internal paper that explains what our artificial-cipher tests have taught us. It separates finding the right alphabet, having the needed words in the dictionary, choosing among anagrams, and recognizing when a plausible answer is wrong.

The most useful result is not a proposed Voynich translation. It is a set of concrete checks that can expose false readings: a wrong alphabet can score better than the correct one, a unique dictionary answer can still be wrong, and more vocabulary can increase both correct answers and mistakes. Context does help on real known-language passages, and its advantage weakens when we scramble their order.

The draft includes these successes and limitations in one place, with figures and an accessible explanation. It is not ready for journal submission: the main algorithms have prior art, the texts are limited modern controls, and independent review and stronger rejection tests remain. Next we will test what our current score cannot distinguish before applying any confidence claim to unknown writing.

## Deliverables

- [Internal manuscript](../papers/decoder_controls/v0.1/manuscript.md) and seven-page PDF.
- [Readiness note](../papers/decoder_controls/v0.1/READINESS.md).
- Exact numerical evidence, [five result tables](../results/E080/v1/tables.json) and documentary claim anchors.
- Source acquisition, derivative provenance, public exposure record and [validation](../results/E080/v1/validation.json).

The two earlier paper projects and all prior experiment artifacts remain unchanged. No publication, submission, upload or researcher contact occurred.

## Prior-art boundary

The bounded primary-source review reinforces that contextual decipherment, vocabulary ceilings and key uncertainty are established topics. The draft explicitly distinguishes our simple dictionary-hit baseline from Hauer and Kondrak's combined character/word scoring, and our distinct-bag objective from Ravi and Knight's symbol-type sampling. Exact local counterexamples against our baseline are not a refutation of those published methods. Novelty remains unresolved; the possible contribution is the reproducible control suite and documented error mechanisms.

Five primary papers were inspected, including the existing Hauer-Kondrak source. Four additional PDFs were preserved from ACL Anthology, totaling3,626,468 bytes. Six search queries were used. Source reading exposed only published manuscript examples already disclosed or now logged as unlocated public material; no native computational holdout was opened.

## Verification and editorial preservation

147 exact saved selectors, five tables,90 manuscript-to-PDF text checks,11 source anchors and all3,501 previous sealed hashes pass. All seven final rendered pages were visually reviewed; unchanged first pages were verified byte-identical to their reviewed images. The initial layout and final render are both preserved; table splitting and caption spacing were improved without changing scientific results. The PDF is a final internal review artifact, not a publication-ready paper.

## Research decision

Close further local weight, dictionary-size and context-parameter tuning on the current exposed passages. Register [E081 order-blind score collision certificate](../experiments/E081_design_brief.md), then consider equal-budget letter-redistribution controls. Confidence must address false explanations, not merely reward a good fit. Historical glyph evidence and independent botanical assessment remain separate prerequisites for manuscript interpretation.
