_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E153: Better practice-page reading and explicit empty-input refusal

2026-10-02. [Frozen protocol](../experiments/E153_nonlinear_fit_protocol_v1.md), exposure ledger, metrics, final model freeze, [independent verification](../results/E153/v1/validation.json).

## Registered engineering result

All 200 balanced epochs and 184 final outputs completed. Each arm received 16,800 updates: 42 real rows and 42 matched empty-input sequences per epoch. Both arms used identical initialization and order, while the control associated each real row with the next eligible source row's target. No source2 pixels or native text/image were accessed.

The paired model's fixed beam32 output has 141 edits over 671 source-export characters (CER 0.210134), compared with 536 edits (0.798808) for mispaired training scored against the original targets. Four of 42 paired lines are exact export matches. All four software blank lengths return empty sequences under both decoders and both arms. The registered joint source-fit/null prediction passes.

| Model | Decoder | Input | Characters emitted | Edits / target characters | CER | Correct lines | Nonempty outputs |
|---|---|---|---:|---:|---:|---:|---:|
| paired | greedy | source1_fit | 534 | 145 / 671 | 0.216095 | 4 | 42 |
| paired | greedy | software_blank | 0 | 0 / 0 | undefined | 4 | 0 |
| paired | beam32 | source1_fit | 542 | 141 / 671 | 0.210134 | 4 | 42 |
| paired | beam32 | software_blank | 0 | 0 / 0 | undefined | 4 | 0 |
| mispaired | greedy | source1_fit | 441 | 540 / 671 | 0.804769 | 0 | 42 |
| mispaired | greedy | software_blank | 0 | 0 / 0 | undefined | 4 | 0 |
| mispaired | beam32 | source1_fit | 445 | 536 / 671 | 0.798808 | 0 | 42 |
| mispaired | beam32 | software_blank | 0 | 0 / 0 | undefined | 4 | 0 |


## Scope and integrity

All 42 eligible source1 rows are FIT here. The earlier 19 FIT / 23 development roles remain in the immutable E143 contract and explicit exposure ledger; this report makes no held-out accuracy claim. Historical line-export policies, touching source masks, ligatures and omitted marks remain qualified. Exact export agreement does not certify glyph-level truth, phonetics or translation.

The independent verifier reconstructs initialization, tanh backpropagation, joint clipping and Adam updates, checks every epoch's common order/objectives and all saved optimizer arrays, and separately recomputes edit scores and complete-sequence probabilities. Known-answer CTC and bounded beam fixtures remain part of verification. Forty fixtures pass; all33,600 updates,11checkpoints,184final outputs,368independent selected/target probabilities and2,944beam bounds are checked. All9,612prior hashes pass. The first verifier used G*5/norm rather than G*(5/norm); a tight late checkpoint comparison failed. That verifier/failure is preserved, arithmetic ordering was aligned without changing the frozen model or tolerance, and the complete replay passed. The CTC gradient core is reused after E144/E152 independent exhaustive and numerical checks; the training driver, layer algebra and optimizer are replayed separately. Blank targets have length zero, so their CER is undefined; false emitted characters and nonempty-output counts are reported directly.

These are zero-ink software controls, not scanned paper backgrounds or unfamiliar symbols. The next experiment freezes this final checkpoint and the unchanged preprocessing before fetching the second manuscript image. Its XML text was already exposed; prospective new-pixel transport is the appropriate claim, not pristine language or manuscript discovery. No further same-page epochs, architecture or beam searches are authorized by this result.

## Plain-language explanation

We trained a more flexible reader on the first practice page, whose written language is already known. We also taught it that empty input should give an empty answer. A second model received deliberately mismatched line labels, helping us check whether correct image/text pairing matters.

The correctly paired model now needs about 21 character edits per 100 reference characters on the page it practiced on. The wrong-label control needs about 80. Four full lines match, and the empty examples produce no invented writing. These results are encouraging, but the reader is still imperfect and has only been judged on its practice page.

This is progress in checking our research tools, not a decipherment of Voynich. We will next lock the reader's settings and test a different manuscript picture. A good practice score does not guarantee that it will read a new page or cope with unfamiliar marks.
