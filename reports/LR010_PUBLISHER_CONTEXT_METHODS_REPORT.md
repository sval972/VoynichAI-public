# LR010 — Indexed publisher methods and context-assisted reading

2026-10-04. Partial primary-source documentary review; no manuscript decoding.

## Evidence and scope

Ordinary web search returned indexed passages from the [original Cryptologia article](https://www.tandfonline.com/doi/full/10.1080/01611194.2025.2566408). Direct HTML access returned403. The retained response contains gaps, missing table contents and an inconsistent grammar endpoint. It is not the complete paper. LR009's failed main-PDF access and unexamined original workbook remain unchanged.

The introduction requires limited ambiguity. Section2.5 prioritizes unigram readings, otherwise splitting prefixes and suffixes. Section2.7 recommends checking and re-encrypting ambiguous output, then permits contextual choice among surviving bigram readings. Section2.3 uses discarded cards and shuffled resets. Section3 combines52/78-card experiments on several Latin/Italian sources. The design derives from native frequency fitting. Data availability distinguishes original Excel implementations from Python versions.

## Implications for this project

E201–E203 establish implementation-specific limits: ordinary v2 recovery and reachable separator-loss ambiguity coexist. Unconditional uniqueness is a stronger target than the publication's contextual procedure. Those negative results must be preserved without promoting them to a paper-wide refutation.

Conversely, a reader finding a plausible phrase does not demonstrate recovery. A context resolver needs known answers, retained alternatives, unrelated-context controls and explicit wrong/unknown counts. The key must be supplied in the first qualification experiment; unknown-key recovery is a separate question. Success cannot be transferred to manuscript passages or used to choose native letter sounds.

Native-informed design overlap remains discovery fit. E205 shape coverage cannot identify a plaintext key because its structural measures survive relabeling. E210's independent-letter example addresses the supplement's amplitude criterion; the complete article's scaling analysis remains unreviewed. No historical language, mechanism or translation is established.

Published Virgil/Caesar examples and article summaries are documentary discovery only. They enter no new feature design, key selection, native aggregate or fresh confirmation. Computational split roles remain unchanged.

## Plain-language explanation

**Question.** What does the original cipher proposal expect a reader to do when several readings are possible?

**Approach.** We checked indexed passages from the publisher against our preserved source review and tests.

**Findings.** The proposal allows the reader to use context. Our tests show genuine ambiguity in particular Python implementations, so the next useful test is whether context selects the correct known message.

**Limits.** A sensible-looking sentence can still be wrong. We have not read every main-paper passage or inspected the original spreadsheet, and no manuscript text has been translated.

**Next step.** Qualify a fixed context decoder on known messages with wrong-context controls. Complete the separately registered image-reader comparison and its audit.

[Scope](../literature/notes/LR010_publisher_methods_scope.md), checked anchors, source retention, qualification.
