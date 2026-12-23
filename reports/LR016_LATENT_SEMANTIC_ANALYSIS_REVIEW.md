# LR016 — Local similarity is useful structure, but does not establish meaning

2026-10-04. Bounded primary documentary review complete: four queries, eight opens and four cached finds. No local replication, native statistics or decipherment claim.

## Primary-source summary

Layfield and Davis compare term-count spaces reduced by SVD, using 20/30/40-term blocks and three weighting schemes. Adjacent blocks are compared with ten shuffled orders. They report significant ordered similarity, and low similarities near some manuscript transitions. Segmentation uses overlapping collections of twenty blocks. They remove automatically selected frequent terms and uncertain manuscript terms; labels are excluded. Rank 75 follows a sweep and several heuristics on the analyzed datasets. The authors explicitly characterize internal structure rather than generalization. Their artificial self-citation text gives a similar coherence pattern. They argue abrupt A/B transitions and differences among sections weaken that explanation, while acknowledging alternative manuscript order and scribal freedom. The paper suggests semantic content; it does not provide a translation. [Authors' primary article](https://www.researchgate.net/publication/405027080_The_Application_of_Latent_Semantic_Analysis_to_the_Voynich_Manuscript), [reported DOI](https://doi.org/10.63744/2ezxpskcezq4).

## Our assessment — inferences and limits

Distributional similarity is a sensible exploratory locator. However, the method's name does not make a cosine score evidence of a specific meaning. A term-count matrix discards token order inside its documents. Distinct ordered strings can therefore be indistinguishable to that measurement. This is a mathematical limitation, not a finding about whether Voynich contains meaning.

The reported adjacency comparison addresses a shuffled-order null. Rejecting that null cannot by itself reject an arbitrary structured process, local copying, changing formatting, or vocabulary changes without meanings. Abrupt changes require a control that can itself change abruptly; gradual drift alone is too narrow a null. E224 already shows fixed rules can change population frequencies. A new measurement-specific control should ask whether a completely specified nonsemantic process gives both positive adjacency and an abrupt similarity boundary.

Repeated comparisons share blocks. A test treating every cosine as an independent observation would need a dependence justification. We have not reconstructed the paper's p-values and do not assert they are numerically wrong. A future experiment should randomize whole permitted units and repeat any selected rank/window/weighting inside each null run, or fix them before evaluation. Selecting a representation for exploratory contrast is permissible; it is not an unused predictive test.

Hand, section and distribution classes overlap. A low transition score alone cannot separate causal explanations involving subject matter, writing habits or encoding rules. E007's matched-support limitation remains relevant. Our future controls must first establish adequate comparisons within the training groups; unavailable comparisons should be reported unavailable.

No translated anchors, physical reading units, historical key or sound values follow from this review. It does not establish or exclude Hebrew. E205's native fixed-book failures and the uncertain Bax/juniper clue remain unchanged.

## Access, retained evidence and exposure

The DOI open returned an error and publisher-domain discovery did not supply the full article. Relied-on text is the authors' full article displayed by ResearchGate. We read returned method/result/discussion/conclusion/appendix excerpts, not every line or embedded figure. No image-based plot reconstruction, software run, exact generator version/seed verification or replication was performed. Other search hits and incidental linked abstracts are leads only.

All five exact tool returns, call arguments, return types and ordered chunks are retained under literature/raw/LR016_tool_chunks, with retention checksums. Published native examples incidentally returned during documentary reading remain excluded from feature design, anchors and fresh confirmation. No local manuscript, CAL or FINAL text entered. The bounded access budget is closed.

## Decision and next step

Retain LSA as a possible locator after measurement controls. Register E252 separately: a small source-free term-count construction with an explicit nonsemantic generation rule, exact whole-document permutation null, and independent SVD checks. Test adjacency and abrupt boundaries together. This will establish a counterexample's scope, not replicate the native study or estimate how likely Voynich is to be meaningful. A subsequent manuscript comparison still needs its own protocol and exposure controls.

## Plain-language explanation

**Question.** Can a method that finds nearby blocks similar tell us what the manuscript means?

**Approach.** I checked the study's method and controls, then separated what a similarity measurement can show from what a translation would require.

**Findings.** This gives us a useful question about structure. We still need evidence connecting writing to meaning.

**Limitations.** Similarity alone cannot identify words, sounds, a language or a translation. We did not repeat the study or inspect every figure.

**Next step.** Check the measurement on a deliberately meaningless control before using it to guide a manuscript experiment.
