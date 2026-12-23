# E427 — Independent synthetic whole-network conformance: PASS

Predictions: {'N1': 'PASS', 'N2': 'PASS_EXACT_REPLAY', 'N3': 'PASS', 'N4': 'PASS', 'N5': 'PASS'}. Four fixed synthetic inputs height120/widths16,25,41,257;19layers each/76layer comparisons. Independent NumPy64 implements allconvolutions/pools/height-major reshape/three bidirectional recurrent stages/projection from exact E426parameters. Evaluation dropout is identity. CPU32max absolute difference1.5058046319182949e-05, within frozen1e-4; CPU64max3.5527136788005009e-14, within frozen1e-9. Allstates finite; independent same-runtime replay of152CPU32/64states is exact, maxdifference0.0. CPU64 is a declared precision control; previous experiments and CPU32gates unchanged.

Eleven analytic/scalar/multichannel/pool/reshape/refusal fixtures pass. Height-major feature ordering is explicitly qualified, avoiding a plausible channel-order substitution. Allinput arrays/per-layer outputs/NumPy references preserved. This is arithmetic fidelity on these synthetic cases, not a universal floating-point error bound or real-line accuracy.

Two seeded synthetic pixel cases match independent tensor construction exactly: grayscale15x7/RGB19x8, conversionL/int-proportional Lanczos/white16padding/float32conversion/max-inversion. Both constructions share Pillow's resampling kernel; the pipeline assembly differs, not the resampling implementation. No manuscript pixels, cropping/mask correction or annotation reinterpretation. The default baseline normalization-disabled route is qualified for these cases, not proof of exact dataset-row preprocessing provenance.

All3,280invented threeclass paths lengths0–7 give the exact independent repeat-collapse/blank-removal a/breading. No supplied or predicted corpus strings enter the test. Whole pretrained network/decoder could still make incorrect confident readings on real images. Expected/unknown upstream TRAIN overlap remains; no held-out/generalization/native-unit truth or key/language/meaning claim.

Body24.19seconds/producer guard37.38seconds, physical guards clean. No model updates or requested GPU computation. Exact source/runtime/model bindings retained, optional upstream warnings preserved. No Azure requirement. Next a separately frozen whole-source known-TRAIN implementation canary, with fixed controls and rawcodepoint metrics; no protectedopening even if it passes.

## Plain-language explanation

**Question.** Does the loaded reader calculate and prepare inputs as its documented implementation requires?

**Approach.** We used artificial images and numeric inputs, compared every network layer with separately written formulas, and tested all short toy decoder paths.

**Findings.** The fixed numeric, preparation and decoder checks passed. Repeating the CPU calculations gave exactly the same stored results.

**Limitations.** Correct calculations do not prove correct reading. These were artificial inputs, and the model may already know the training lines we will test.

**Next step.** Run a controlled test on the existing known training images, preserving all outputs and failures. This still does not decipher Voynich.
