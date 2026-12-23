# E198 — Frozen same-parameter horizontal context historical FIT comparison

## Question and readiness dependency

Conditional on E197 numerical/replay/shape readiness passing, does the wider named horizontal configuration improve known-script FIT reading relative to the matched near reader? E195 omission diagnosis motivates this bounded engineering question; it does not prove context is the cause. This is adaptive FIT design after E191 results and reused generated probes, not a heldout model-selection test. No language/translation/newsource/native/CAL/FINAL/unselected/author-test exposure. All historical raw files and documentary labels stay unchanged.

## Fixed inputs, models and budget

All176 E191 practice lines/four FIT sources/92original+84added literal-punctuation targets retained, same32opaque sequence classes/space distinction, same528original-shrink-expand views/canonicalC input and source masks, same cyclic wrong-label donors/feasibility/width schedule. Original E172 feature arrays must remain bit-exact. No label correction or resampling beyond the frozen E191 recipe.

Four fresh pixel arms paired_near,mispaired_near,paired_wide,mispaired_wide in that order. ContextPixelReader from E196: near horizontal dilations/padding(1,1,1), wide(1,2,4), same7,696parameter shapes/seed191003 tensors/outputstride2/height32. Wider15vs7span changes sparse support/edge behavior too. All four initial parameter tensors equal exactly. E191 pairedpixel/mispairedpixel form the exact near reproduction control; no old learned weights initialize new arms.

Exactly E191 training: 600rounds; balanced source cycles8per source per round/32real lines, seed191003 streams and permutation; odd original/even alternately shrink-expand. Each sampled line real then generated empty, across four arms; CTC/targetlength or4*CTC/T; explicit feasibility/nozero-infinity; GPUfloat32/CPUCTCdouble; Adam.001/.9/.999/eps1e-8/foreach-fused-amsgradFalse; globaldoublegradientnormclip5/deterministic runtime. 38,400updates/arm/153,600total/19,200matchedempty rasters. Same fixed white/constant/ramp/Gaussian schedule. Recordeveryloss/norm/step/order/recipe/hash/samplecount. Full P/m/v/step at0/every20/600. Endpoint600only; no favorable-checkpoint selection. Trainingcap3,600seconds after complete round retains incomplete/checkpoint and forbids endpoint interpretation. Inferencecap3,600seconds separately retains incomplete outputs/no scored predicates. No overwrite/silentresume.

## Predictions and complete results

Endpoint all256rows (176FIT+80E191reusedgeneratedbackgrounds) ×4arms ×greedy/beam32 =2,048decodes/1,024emissions. Frozen beam width32 algorithm unchanged; no lexicon/language model. All48source/background metrics/64original-added subsets/8equal-source macros/8backgroundtotals saved.

Primary context prediction: paired_wide beam CER is strictly lower than paired_near in EACH of four FIT sources. Primary correspondence remains BOTH contexts beating their own mispaired beam CER in EACHsource. Wider candidate fit predicate: paired_wide beam CER<=50% in EACHsource. Wider candidate refusal predicate: paired_wide BOTHgreedy/beam produce empty results on ALL80generatedbackgrounds. Joint engineering requires all four predicates. Record every source and conjunct, allwronglabel/near performance, evenwhenjointfails. Near sourcefit/refusal may repeat E191 failures and cannot be silently dropped. Macro/source deltas/greedy scores descriptive; no outcome-selected criterion or CAL tuning. Generating few false positives is not natural-paper refusal; E175's zero-qualified-natural-blank denominator remains.

## Correctness and exact baseline

55 scientific fixtures: E191's45 plus E196context8 and independentCPUreplay2. RawXMLliteral targets/minimumframes/JPEG/masks/528views reconstructed independently; scalarfeatures<=5e-15 and roundedfloat32exact/E172features bit-exact. Independent balanced sampling/19,200empty rasters/regeneratedinitNumPy(seed191003) without model constructor. Separately orchestrated functionalTorch/CPUCTC/backprop/clip/Adam replays every153,600update/31fullstates/1,024emissions exactly. Torch primitives/Adam shared; mathematical independence is E196 directNumPy/directions, not a second autodiff library. Replay operationalcap7,200seconds after complete round preserves verification_incomplete and forbids PASS.

All2,048decodes/4,096explicitCTCgraphprobabilities within1e-8; every pruned beam hypothesis is a lowerbound against exact graphsum. Same qualified beam algorithm shared, not an independent beam implementation. Reconstruct all metrics/predicates and prior seals. Registered exact reproduction check: E191's76,800pixel updates/31states/512emissions equal fresh near arms exactly. Any failure retained before amendment; no relaxed tolerances or selected endpoints.

## Machine notice and next gate

Notify before launch: estimated60–90minutes training/decoding/full independent replay, under150MBnewresults, under3GBRAM/GPUallocatedunder2GB (drivercontext extra). Checkpoints every20rounds, stdout/progress files and storageguard20seconds; stop immediately on newdisk154/NTFS140/queryfailure. Use existing D runtime; noAzure or driver/global changes. Allowance still ample for complete experiment/replay; continue goal around5%after result. Even a successful FIT comparison does not authorize unseen-source/native transfer or physicalglyph claims. Preserve prior negative results. Everyreport plain-language and localcommit; no publication/contact.
