# E163: Frozen posterior and controlled-length diagnosis

## Registration and scope

Adaptive diagnosis following E162; no fitting, threshold change, source acquisition, or CAL/FINAL/native exposure. Pin the verified E162 round600 endpoint and the unchanged E156 generated-background recipes. Correctness tests and orchestration are written before registration; actual frozen model scoring starts only after registration succeeds. All previous controls remain development controls.

## Question and predictions

1. Every nonempty paired_varied beam32 output in the original64-case grid has exact selected-transcript probability strictly greater than exact empty-transcript probability. Require at least one nonempty result, rather than accepting a vacuous pass.
2. At least one paired_varied case with repetition2,4,or8 has an empty greedy transcript but a nonempty beam32 transcript.

The second test isolates score repetition rather than changing physical images. Failure is retained; do not select another base noise seed or introduce a confidence threshold to repair it. Sequence probability is not calibrated correctness.

## Frozen construction

Four E162 arms: paired_white,mispaired_white,paired_varied,mispaired_varied. Original grid: T40,80,160,320; constant,horizontal_ramp,vertical_ramp,Gaussian_noise; amplitude0,8,24,64. The unchanged E156 formula and seed produce64 images. Each model scores all64 using the existing41-feature frontend and64-hidden tanh emissions. Save each exact float64 score matrix, input raster checksum and feature checksum.

Controlled repetition uses the16 originalT40 score blocks per arm. Repeat each entire40-row block1,2,4,8 times without scoring new pixels. This yields64 software sequences per arm. Both greedy and beam32 decode all128 sequences:1024 outputs total. Record all labels, greedy nonblank/neighbor-repeat accounting, exact empty and selected log probabilities, margins and pruned beam mass. Preserve all cases, including duplicate white rasters. There are52 unique original rasters; repetition is not an extra52 physical scans.

## Verification and limits

Independent code reconstructs all original rasters and scalar frontend features, computes fixed network emissions, checks model SHA, original E162 background outputs, all1024 outputs and independently evaluated transcript graph probabilities. Verify all64 repeated block constructions and empty log-probability scaling per arm, argmax-pattern repetition and greedy collapse identity. Check returned beam hypotheses against exact graph probability. Reuse source-free CTC,beam,nonlinear,background and diagnostic fixtures. No interpretation of glyphs or sounds follows from these software identities.

## Resources and stopping

CPU only; expected3–8minutes scoring plus independent verification, less10MB artifacts. Fixed600-second scoring cap checked after each complete output; preserve any partial outputs and classify predictions incomplete rather than reuse a partial endpoint. Progress every32 outputs. No long unattended job, GPU or Azure requirement. Any execution failure is preserved in a fresh failure record. No fit or accuracy-selected checkpoints.
