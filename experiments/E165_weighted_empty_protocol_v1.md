# E165: Matched stronger-empty objective continuation

## Registration and exposure

Adaptive registered comparison after E164 verification. Use the E162 round600 paired_varied and mispaired_varied states, exactly92FITrows and unchanged generated training negatives. No CAL/FINAL/unselected/author-test/native source acquisition. The Hebrew/Aramaic control alphabet is an editorial known-script target, not evidence for a Voynich language. Preserve E160 volume failure, E161/E162 readiness/refusal failures and E162 IO failure/resumption.

## Four matched arms and fixed budget

Clone paired_varied into paired_1/paired_4 and mispaired_varied into mispaired_1/mispaired_4. Restore exact weights, Adam first/second moments and step38400. The suffix fixes the empty-loss coefficient to1or4. Positive loss and gradients remain per-target CTC; empty remains per-time CTC, then multiply loss and gradients by the fixed coefficient. Existing global norm clipping5 and Adam .01/.9/.999/epsilon1e-8 apply after scaling, so fourtimes the loss does not imply fourtimes the parameter movement.

Advance the E161 balanced source sampler600rounds without training; continue rounds601–800,8draws/source/round and32real-plus-empty sequences/round/arm. Same cyclic within-source wrong targets, original features41/hidden64/classes30 and exact RTL preprocessing. Empty global occurrence19200–25599 uses the unchanged E161 schedule/families/amplitudes/seeds; never insert a discovered failure raster. Fourarms get12800newupdates each,51200total; endpointstep51200/arm. Source counts6400cumulative draws/group. Save starting600 and every20round checkpoint; sole endpoint800, no intermediate outcome selection.

## Frozen evaluation

Freeze all final weights bySHA before scoring. Both greedy and beam32 score all92FITlines,64reused E156backgrounds, and16prospective Gaussian construction cases T40/80/160/320 byA0/8/24/64. New noise seed165000+10000*T+A, all other normal/clipping/rounding formulas unchanged. A0whitecases deliberately duplicateexistingwhite, leaving twelve newly seeded nonwhite images; these are not natural-background observations or independent manuscripts. Keep roles distinct and retain every case. Fourarms/twodecoders/172cases=1376outputs.

Primary joint prediction requires all fixed training/evaluation, every paired_4beam FITsourceCER<=.50and strictly below mispaired_4in thatsource; paired_4greedy andbeam both empty across all80backgroundconstructions; and paired_4equal-source beamCER <= paired_1macro+.05. Report each component independently. Secondary mechanism prediction: paired_4beam total background nonempty count strictly below paired_1. No coefficient, seed, threshold, decoder or subset search follows a failure. A pass is only finite adaptive practice/generated-control readiness.

## Correctness, runtime and preservation

Before fitting: source-free coefficient derivatives/normalization/preservation/invalid-parameter tests plus nonlinear CTC, exact CTC/beam, sampler, background, state-restoration and verified-writer fixtures. Independent full51200newupdate replay,600-skipped-plus200resumed source schedule,6400empty raster hashes,11checkpoints, all1376outputs/probabilities/beam bounds/metrics and all previous source hashes. Preserve runtime versions and any failed execution with last intact checkpoint. Buffered exclusive/verified NPZ writer; no retry silently changes a scientific endpoint.

CPU only. Expected10–18minutes training/evaluation plus5–15minutes independent verification, under15MB artifacts. Training cap600seconds after a completedround; evaluation cap900seconds after a completedexample. Cap endpoints remain incomplete, not successful rescue evaluations. Progress every20rounds/every43outputs. Notify user before live run. No GPU, Azure resource or new external acquisition. Subsequent source transport needs a distinct frozen contract; native and external final groups remain closed.
