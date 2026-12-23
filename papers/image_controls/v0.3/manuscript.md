_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Image and sequence-reading controls for manuscript research

Internal methods note, version 0.3, VoynichAI, 2026-10-02. Unpublished. This additive edition preserves [version 0.2](../v0.2/manuscript.md), [version 0.1](../v0.1/manuscript.md), and all prior decoder/boundary/Arabic papers. Broad novelty, authorship, source rights and independent paleography review remain open.

## Abstract


## Sequence probabilities and supported reading

CTC assigns complete-sequence probability by summing blank/repetition-collapse paths. Its method and approximate best-path limitation are credited to Graves and colleagues' [primary ICML2006paper](https://www.cs.toronto.edu/~graves/icml_2006.pdf), selectively reviewed in E148. The project contributes no claim to inventing CTC or prefix decoding. Our forward/backward convention and gradients were checked independently against tiny exhaustive paths and numerical derivatives.

The E149bounded prefix decoder matches exhaustive complete-sequence probabilities in known-answer fixtures. Pruning retains lower bounds, not calibrated confidence; beam32is an approximation and larger beams need not improve edit accuracy. E150then fixes the earlier linear weights and scores both decoder and image controls. The blank-image ablation below is scored against the original development text for comparability; it is distinct from the true-empty-reference construction tests later in this note.

Table 1. Frozen linear model: posterior decoding and image ablation

| View | Emitted characters | Edits | Reference characters | CER | Exact lines |
| --- | --- | --- | --- | --- | --- |
| paired, actual, beam 1 | 45 | 330 | 359 | 91.92% | 0 |
| mispaired, actual, beam 1 | 41 | 334 | 359 | 93.04% | 0 |
| paired, blank, beam 1 | 23 | 343 | 359 | 95.54% | 0 |
| paired, actual, beam 32 | 93 | 295 | 359 | 82.17% | 0 |
| mispaired, actual, beam 32 | 93 | 302 | 359 | 84.12% | 0 |
| paired, blank, beam 32 | 633 | 604 | 359 | 168.25% | 0 |

More probable selected sequences and longer answers lower paired real-image error, while blank-image features emit633 characters across 23 development rows at beam32. These unsupported outputs show why probability gain does not certify ink evidence. The old frozen readiness and ordering failures remain failures.


## Qualified source identity, roles and exposure

The retained source XMLs supply whole-line String exports, including spaces, editorial uncertainty and ligatures. Their exact archive/catalogue joins identify different shelfmarks, BnFheb.1349and34, in the same Ashkenazi/Biblical category with author-training designations and unspecified dates. Documentary shelfmark distinction does not establish independent scribes or a representative population.

Source1has65 lines, of which 42 meet the unchanged whole-line export rule. Its original19 FIT / 23 development eligible rows remain preserved in E143and earlier results. E153explicitly releases all 42 into FIT before training. Source2XML text was already exposed in E083/E100; its pixels were kept unopened through final model and transport-contract freeze. The E154image was fetched through two bounded original-archive ranges, with exact filename/CRC/frame checks. Programmatic evaluation preceded visual review, and no source2label influenced training or changed feature rules. Thus this is qualified new-pixel transport, not historically pristine text validation.

Original source contours still overlap and cannot certify glyph ownership; source/editorial/allograph policies remain unresolved. The second page's34eligible rows are evaluated without internal mark cleaning or source repair. Sixteen whole marked rows remain excluded. Main native split/exposure records are separate; the final26 Voynich test groups stay computationally closed.

## Frozen nonlinear fit and new-picture result

The emission network has one 64-unit tanh hidden layer and30 output classes, without recurrent state. Fixed masked/aspect-preserved gray images yield8 vertical ink bins and five time-context positions plus a constant bias. Preprocessing uses the known source's RTL direction and does not assert Voynich direction. Both paired and cyclically mispaired arms share initialization/order/budget. Each source row is followed by a matched-time zero-ink sequence with an empty target. Real loss is normalized per target length, empty loss per input time; a joint clipped Adam update uses one step counter for both matrices.


Table 2. Frozen nonlinear model: practice and new-picture scopes

| View | Emitted characters | Edits | Reference characters | CER | Exact lines |
| --- | --- | --- | --- | --- | --- |
| Source1 FIT, paired, greedy | 534 | 145 | 671 | 21.61% | 4 |
| Source1 FIT, paired, beam32 | 542 | 141 | 671 | 21.01% | 4 |
| Source1 FIT, mispaired, greedy | 441 | 540 | 671 | 80.48% | 0 |
| Source1 FIT, mispaired, beam32 | 445 | 536 | 671 | 79.88% | 0 |
| Source2 new pixels, paired, greedy | 330 | 557 | 681 | 81.79% | 0 |
| Source2 new pixels, paired, beam32 | 331 | 554 | 681 | 81.35% | 0 |
| Source2 new pixels, mispaired, greedy | 286 | 592 | 681 | 86.93% | 0 |
| Source2 new pixels, mispaired, beam32 | 285 | 589 | 681 | 86.49% | 0 |

The paired practice result passes the predeclared source-fit engineering target and correctly handles fixed software blanks. New-picture paired beam32beats its wrong-label control by 35 edits, passing the deliberately modest transport comparison, but fails the stronger CER <= 50% readiness marker. Zero new-picture lines are exact. Target-sequence loss ranks the mispaired arm better on this second scope even though edit score ranks paired better. These scores are distinct and neither yields a calibrated correctness probability.

## Ordering and output length

Permutation controls preserve feature-row multisets while changing adjacency and collapse; mean replacement preserves only the average. Overlapping context windows mean these transformations are not physical handwritten pages or independent tests of direction. The scopes are already exposed, so E155is exploratory diagnosis rather than a rescue evaluation.

Table 3. Paired greedy ordering control

| Scope | Original edits | Permutation median | Minimum | Maximum | Draws worse than original |
| --- | --- | --- | --- | --- | --- |
| Source1 FIT | 145 | 521.0 | 510 | 531 | 20 |
| Source2 exposed diagnostic | 557 | 569.5 | 563 | 579 | 20 |

Paired greedy output lengths are534against671reference characters on source1and330against681on source2. Let N count nonblank argmax frames and R count neighboring equal nonblank frames: collapsed greedy length is exactlyN−R. Summed per-line absolute length lower bounds account for137of145practice edits and365of557new-picture edits. These bounds do not identify missing physical marks. Full optimal edit-operation sets preserve marginal deletion/insertion/substitution ranges rather than selecting an arbitrary alignment or treating incompatible extrema as one alignment.

## Empty-input stress beyond pure white

E156freezes four feature-time lengths, four letter-free background families and four amplitudes. The64 construction cases contain16 deliberately repeated white controls and52 distinct pixel hashes. No writing is inserted. Constant gray, horizontal/vertical shading and Gaussian noise are generated by pinned recipes, quantized to uint8and passed through unchanged preprocessing.

Table 4. Constructed background false output with empty references

| Model/decoder | Construction cases | Nonempty outputs | Inserted characters |
| --- | --- | --- | --- |
| paired, greedy | 64 | 8 | 56 |
| paired, beam32 | 64 | 12 | 67 |
| mispaired, greedy | 64 | 20 | 121 |
| mispaired, beam32 | 64 | 20 | 142 |

All white controls remain empty. Paired nonempty outputs occur at the strongest amplitude in this finite grid. The noisy construction has mean 191 and SD 64 before clipping, so it is a strong synthetic shift rather than a measured ordinary-paper failure rate. Beam32increases unsupported output relative to greedy. Empty-reference CER is undefined; insertions and nonempty counts are the appropriate measures.


These results do not establish how often an actual scanned blank, unknown symbol or historical allograph will be falsely read. They demonstrate that white-input refusal is narrower than robust refusal. No post-failure threshold, subset or retraining is selected.

## Integrity and limitations

Protocols, raw sources/checksums, source spans, role/exposure changes, every output, checkpoints and independent verifiers remain in E149–E156. Failed verification attempts are preserved: clipping arithmetic ordering was aligned for exact replay, and independent floating mean reductions required a documented machine-precision tolerance while raster/mask bytes stayed exact. Frozen models and scientific results were unchanged. Numerical correctness does not establish source-label fidelity or external validity.

The system fits one source page, uses a single fixed seed and a deliberately small architecture. A second manuscript picture and constructed backgrounds are finite, dependent controls. No statistical population confidence, method novelty, decipherment percentage or accepted language is inferred. Rights/allograph policy, independent glyph/background review, broader primary prior art and publication/authorship decisions remain open. No external publication, researcher contact, GPU or Azure resource was needed.

## Next research gates

Inventory exact documentary manuscript groups and external author split assignments before choosing diverse training material. Preserve known-source exposure and author-test closure; do not turn source2into a fresh validation claim. More data should be tied to a frozen source-group evaluation, editorial-policy audit and independently reviewed background/glyph controls. New training needs a registered capacity/budget/null design and a frozen test that requires reliable reading rather than merely beating a weak control. Native final-test exposure stays closed.

## Plain-language explanation

We are checking whether our tools can tell reliable reading from convincing-looking guesses. First we used a known-language practice page, then locked the reader and tested a different manuscript picture. We also scrambled image features and supplied generated backgrounds without writing.

The reader gets much better on its practice page: about 21 character edits per 100 reference characters. On the new picture it needs about 81 and gets no complete line right. Scrambling hurts the practice page a lot and the new picture a little. It learned useful patterns, but they transfer poorly.

It also returns nothing on pure white input, yet invents characters on some strongly shaded or noisy backgrounds. Considering more possible transcripts does not fix that problem and can make it worse. These stress tests are synthetic, so they do not measure normal paper or prove that any Voynich marks mean the guessed letters.

The next step is better separated, more varied known-script data and independent checks of what the image labels actually represent. The reader is still a research tool under evaluation. We have not translated Voynich, identified its language or established new phonetic values.
