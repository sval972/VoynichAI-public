# E062 - Internal note on anagram-invariant language proximity

## Plain-language explanation

A second internal research note is now complete. It explains what our language-comparison work can and cannot tell us, in six pages with a plain-language introduction, three evidence tables and an original figure. The earlier terminal-mechanism paper remains unchanged.

The main finding is balanced: the original published score recognizes our known-language controls well, yet word length alone makes almost the same choices, and misleading absent-language matches still prevent a reliable shared cutoff. The note also explains why our exact-sorting restrictions do not rule out arbitrary rearrangements or Hebrew.

This is a research draft, not a decipherment or a peer-reviewed publication. Its purpose is to make the evidence reviewable and prevent stronger claims than the tests support. Next we should move closer to actual decoding: even when a scrambling key is already known, how many words can a fixed training dictionary recover uniquely, and how often do dictionary matches conceal wrong or ambiguous readings?

## Artifacts and scope

Final manuscript: [v0.2 Markdown](../papers/language_fingerprints/v0.2/manuscript.md), six-page PDF, [readiness note](../papers/language_fingerprints/v0.2/READINESS.md). First v0.1 manuscript/PDF and figure remain preserved. Version0.2 changes prose-number spacing, conversational framing and legend contrast only; the numerical sequence is unchanged.

[Protocol](../experiments/E062_methods_note_protocol_v1.md), exact evidence ledger, table data. Sixty-five selectors link directly to sealed results. The note combines fixed sorting bounds, invariant-feature limits, proxy failures, original-module fidelity, positive original-metric rankings, length agreement and absent-language separation failures. It adds no new corpus measurement or chosen threshold.

The original Hauer-Kondrak software remains explicitly attributed and under CC BY-SA4.0. Our replacement modern four-language controls are not the original2016 inputs. Source dependence, adaptive batches, unknown novelty, missing historical/semantic grounding and the limited rejection rule remain visible. No author/venue assigned, submission, publication or researcher contact.

## Verification and preserved issues

All2,196 prior hashes remain intact. Independent checks verify65 numerical selectors,15 table rows and142 manuscript-to-PDF text checks across both editions. Every final page and the original figure were visually inspected; formulas, tables, references and footers are legible without clipping. [Validation](../results/E062/v1/validation.json), visual QA.

The initial text verifier mistakenly removed literal vertical bars from a prose metadata line as though it were a Markdown table. A versioned verifier corrects only that check; the artifact was already correct. Failure record. The image-viewer sandbox helper failed, so authorized local file reads supplied images for inspection. Poppler issued fallback-font warnings, but embedded fonts and formulas rendered correctly. All initial versions and render files remain organized inside the project.

Final PDF SHA256: ecb52771a804ea62d81583d00470ac31c796c92a528a94235cdb0ec07be2bda9. No long-running process, GPU/Azure or native holdout use.

## Next checkpoint

[E063 design](../experiments/E063_design_brief.md) specifies a bounded known-key word-bag lexicon-coverage and ambiguity audit. It is not executed here. At the latest reading98% of the account allowance is used; complete this preservation checkpoint before attempting more work. No reset credit has been redeemed.
