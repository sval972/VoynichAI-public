# E155: Frozen nonlinear ordering and output-length diagnosis

Use only all42E153source1FIT and34E154source2transport feature matrices and the frozen E153final paired/mispaired weights. No fitting, source changes, new pixels/native access or beam selection. Source2is now exposed; exploratory diagnosis cannot rescue E154. Greedy only, no probabilities/alternative decoders required.

Reuse E146feature-control helper exactly: original, reverse, rotate by floorT/2, mean row,20permutations. Seed E146-v1|draw|index; pass index strings source1:i / source2:i to avoid accidental source-key collision. Matched full feature-row multiset preserved for reverse/rotate/permutations; mean only preserves average, not multiset. This does not reverse physical script or create valid handwriting. Same final context5windows, source role FIT versus exposed transport explicitly retained.

3648outputs=2sources x their76totalrows x2arms x24views. Save argmax counts/decoded sequences/edit distances; all optimal marginal operation ranges only for original152row-arm outputs (source1+2). Recompute frozen original greedy metrics againstE153/E154 outputs; no changed score definition.

Primary exploratory mechanism prediction: paired original edit errors strictly below median errors of20permutations separately for source1FIT and source2transport. Report both components and joint result regardless of outcome. Descriptive reverse/rotate/mean/mispaired comparisons and original path/optimal operation ranges. No claims of independent p-values, phonetic unit counts or biological language direction. Permutations reuse overlapping context features and previous ordering controls; no pristine confirmatory claim.

Budget CPU180seconds checked at completed output, checkpoint every200records. Artifacts<10MB, no GPU/Azure. Independent control order, row-count invariance, paths/edit scores/operation ranges and prior hashes; core correctness fixtures required. If cap partial, preserve outputs and primary fails. Next assess refusal beyond software blank, using frozen constructed nuisance/unknown controls or draft evidence synthesis; no automatic same-page model tuning.

Count clarification:76rows combined across both sources x2arms x24views=3648outputs; no extra factor of2sources. Original152outputs include both arms.
