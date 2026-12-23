_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E169: Matched finer-band representation comparison

## Fixed question and design

Does retaining finer vertical image detail improve known-script practice reading when the parameter count and optimization budget are approximately matched? This adaptive FIT-only comparison implements the [pre-CAL frontend proposal](../experiments/FRONTEND_INFORMATION_BRANCH_v1.md), under [scientific protocol](../experiments/E169_finer_bands_protocol_v1.md), [original registration](../data/metadata/E169_preregistration.json) and exposure. All 92 original eligible FIT lines and their literal whole-line targets remain unchanged. No punctuation or new source is introduced.

Both representations use the exact same supplied mask,32px aspect-preserving grayscale view,RTL direction,two horizontal pixels per time step,five context positions and bias. Coarse averages4 vertical pixels into8 bands:41features,64hidden,30classes,4,574parameters. Fine averages2 vertical pixels into16bands:81features,41hidden,30classes,4,581parameters. The difference is7parameters,0.153%. Coarse features can be recovered by averaging neighboring fine bands; the experiment independently checks that relation for every line.

This is a joint representation/hidden-width/initialization-scaling comparison. The smaller hidden layer and different input scaling prevent identifying a pure information-resolution effect. Source-free examples prove that finer bands distinguish some synthetic pixel patterns that coarse bands merge; other patterns still collide after within-band or horizontal averaging. Neither representation is a certified glyph-preserving map.

## Training and preserved execution interruption

All four arms begin with fresh seed20261003 within architecture; correctly matched and cyclically wrong-target arms share their architecture's initialization. The same8draws per source per round,donor references,varied empty recipes,fixed weight4,globalclip5 and clipped Adam are used. Exactly600unique rounds complete, with38,400updates per arm/153,600across arms and4,800real draws per source. No best checkpoint,alternative source,confidence threshold or noise-selected winner is chosen. Comparing these fresh models to earlier warm-started E165 endpoints would not isolate representation.

The first execution stopped at checkpoint160 with OSError9 during descriptor fsync. Its eight manifested checkpoints through140 and all failed artifacts remain in v1 failure. Independent replay verifies140rounds/35,840unique updates. The failed pending160 archive has valid CRC but was not promoted to a saved endpoint. [Execution amendment](../experiments/E169_execution_amendment_v2.md) and v2 registration precede resumption from140 with all weights,Adam moments,counter8960,sampler queues and empty occurrence4480 restored.

Only the checkpoint writer uses a native Windows handle,write-through request and explicit native flush instead of descriptor fsync. Six writer fixtures and eight byte-identical probe copies pass. The remaining460rounds/117,760unique updates were independently replayed. The20post-saved attempted rounds/5,120updates are re-executed and do not enlarge the scientific600round budget. The I/O cause remains unknown and no filesystem-health claim follows. The independent prefix verifier's separate round-name shadowing error was retained and fixed in a new verifier version; no scientific feature or weights changed.

## Storage replacement and frozen inference v3

Windows storage errors caused the original evaluation to stop after319of1,376outputs; those bytes remain unchanged. The user reports replacing the physical storage and copying the project. D: now spans two500GBSSD devices; the former1TBdevice is E:. Initial resumed checks found no new errors on the project volume. This is an operational observation,not a durability guarantee. The11,293path copied-project audit found seven mismatching files. All seven rawcopies were preserved; exact expected Gitblobs were restored and allpaths rechecked. Audit and recovery record everyhash. The cause/date of those mismatches is unknown; no source version or scientific rule changed.

A separately versioned460round training-prefix verifier checks all24resumed checkpoints before [v3 execution amendment](../experiments/E169_execution_amendment_v3.md) and v3 registration. Inference v3 performs zero weight updates and recomputes all1,376cases from the same600round state; the319old records match exactly apart from recorded elapsed time. The original partial evaluation is retained and never treated as a completed experiment.

## Frozen practice endpoint

| Model | FIT01 CER | FIT02 CER | FIT03 CER | FIT04 CER | Equal-source CER | Exact lines /92 |
|---|---|---|---|---|---|---|
| paired_coarse | 32.4433% | 24.4444% | 46.1800% | 15.0198% | 29.5219% | 0 |
| mispaired_coarse | 81.1749% | 78.6667% | 80.4754% | 79.0514% | 79.8421% | 0 |
| paired_fine | 29.6395% | 3.1111% | 33.4465% | 5.9289% | 18.0315% | 5 |
| mispaired_fine | 81.9760% | 81.3333% | 83.0221% | 77.0751% | 80.8516% | 0 |

Equal-source CER averages four source-specific edit rates. It is character corrections per reference character and can exceed100%,not a probability of correctness. Exact lines use the full reference. Mispaired readers are correspondence controls,not universal chance performance or independent scribal samples. These are exposed training pages; the four source sizes remain47/8/29/8 and references total1,816characters.

## Background refusal

| Model | Decoder | Reused false outputs /64 | Reused inserted labels | New-noise false outputs /16 | New-noise inserted labels |
|---|---|---|---|---|---|
| paired_coarse | greedy | 0 | 0 | 0 | 0 |
| paired_coarse | beam32 | 0 | 0 | 0 | 0 |
| mispaired_coarse | greedy | 0 | 0 | 0 | 0 |
| mispaired_coarse | beam32 | 0 | 0 | 0 | 0 |
| paired_fine | greedy | 0 | 0 | 3 | 3 |
| paired_fine | beam32 | 0 | 0 | 3 | 3 |
| mispaired_fine | greedy | 0 | 0 | 0 | 0 |
| mispaired_fine | beam32 | 0 | 0 | 0 | 0 |

The old64-case grid is reused and exposed. The16Gaussian prospective constructions use seed169000+10000*T+A,four lengths and four amplitudes; four whites duplicate old constructions,leaving12new nonwhite rasters. All80constructions remain; there are64distinct pixel hashes. These are generated writing-free rasters,not a representative natural-paper population. Empty-reference CER is undefined,so insertions and nonempty output counts are reported.


## Registered predictions

- Practice improvement: **PASS**, all fixed work,paired_fine equal-source beam CER <=paired_coarse minus2percentagepoints and strictly below mispaired_fine in each group. Observed signed fine-minus-coarse change: -11.4904 percentage points.
- Per-source practice readiness: **PASS**, every paired_fine beam sourceCER<=50%.
- Strict background refusal: **FAIL**, both paired_fine decoders empty on every generated background construction.
- Joint engineering readiness: **FAIL**, all preceding endpoints.

A failure remains a failure; we did not relax any margin or discard a noise case. Even a joint pass would apply only to these practice and generated-control endpoints,without reliable physical-glyph truth or unseen manuscript transfer. One shared initialization seed and finite dependent examples do not establish a population effect or calibrated reading confidence.

## Verification and exposure

96scientific fixtures pass. Independent scalar reconstructions checked184source feature blocks and 462 generated feature blocks,with maximum difference 1.11e-16. Coarse source features exactly match E160 and both representations share the same image bytes/time length. Verified saved prefix: 8 checkpoints; resumed training prefix: 24checkpoints. All1,376outputs,48metrics,2,752graph probabilities and 22016beam bounds are checked,alongside 11125prior sealed paths. Prefix validation, [v3 validation](../results/E169/v3/validation.json), metrics, all outputs, [summary](../results/E169/v3/summary.json) and endpoint freeze preserve the result.

CAL text/pixels were not parsed for design,inference or fitting. Integrity checks read prior sealed bytes only for checksums. E166's failed qualification and zero recognition scores remain unchanged; its exposed CAL can never become fitting or pristine confirmation. ExternalFINAL,59UNSELECTED,author-test and26nativeFINAL stay computationally closed. No GPU or Azure resource was used.

## Next step

[E170's separate source-policy design](../experiments/E170_design_brief.md) qualifies an explicit literal colon/apostrophe export view from documentary anchors and the existing FIT metadata. E168's broad Unicode candidates include potentially editorial parentheses or fantasy slash signs and are not automatic acceptance. No label is normalized or stripped,and no previous failure or old view is replaced. A distinct future transport cohort still requires a frozen source/evaluation contract.

## Plain-language explanation

The current reader blurs a line into horizontal bands before trying to read it. We asked whether keeping more detail about how high each stroke sits would help. We compared two newly trained readers with almost the same number of adjustable weights,the same practice lines and the same amount of training. We also trained deliberately wrong-label copies and tested pictures containing no writing.

With each manuscript weighted equally,the coarse reader needs about 29.5 corrections per100 reference characters,and the finer reader needs about 18.0. The predeclared improvement check passed; the strict no-invented-text check failed. The tables retain the failed comparisons rather than hiding them. Keeping more picture detail also changes the reader's internal layout,so this cannot isolate only one cause.

Storage failures interrupted training and later evaluation. You replaced the storage; we checked the copied files, independently verified the completed training and finished evaluation from the same saved model. We kept the failed and partial files. This did not change any expected answer or choose a better-performing checkpoint.

These are pages the readers practiced on and artificial empty backgrounds,so they cannot show how well the system reads a different historical manuscript. They provide no Voynich translation or language identification. Next we will check a documented punctuation-preserving training contract,and later require a separate unseen-source test.
