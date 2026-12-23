# E478 — Fixed zero-update reader transfer against weak native labels

Freeze before model outputs. Complete47E477TRAIN contexts, source order and provisional E473labels unchanged. This is exploratory agreement with edited EVA proposals, not true native character accuracy, independent transcription, phonetic decoding or translation. Broad context boundaries and source-frame uncertainty retained. No VAL/FINAL input or tuning.

Use the exact E426/E428known-script CATMuS model, weights, strict codec, CPU one thread and deterministic inference. No training, alphabet changes, decoder substitution, vocabulary, enhancement or crop adjustment. Quantize stored float64 RGB with floor(value+.5), refusing nonfinite/out-of-range values. Standard E428 ImageInputTransforms: height120, aspect-preserving width, white16-pixel side padding, grayscale/normalization unchanged.

All47source images plus same-size white and median-gray backgrounds:141cases. Fixed mismatched label donor(position+7)mod47, preserve repeated-label coincidences. Primary literal typed-label edit errors and denominator; NFD secondary only. Strict decode errors distinct from valid empty output. Store every tensor,252-class probability sequence, greedy path, prediction and target timing feasibility; no probability is a semantic confidence.

Exploratory usefulness gates chosen before outputs: literal weak-label CER<=.35, mismatch CER at least.20higher, all94backgrounds empty, no unreadable decodes. This is a practical threshold for proceeding, not a calibrated statistical guarantee. Failures remain failed; blank controls cannot rescue poor native agreement. Prediction expectation is uncertain because known-script training, material, layout and notation differ. Do not infer a source-language rejection from failure.

Ten fixtures (fourquantization/sixmetrics) pass. Bind outputs before independent audit. Auditor independently reconstructs quantized/grayscale/resized/padded tensors, replays all141model outputs exactly, uses separate edit-distance DP and checks unchanged weights, timings and every control. Shared model/codec/Pillow/greedy libraries disclosed; this audits implementation, not physical labels.

CPU expected2–5minutes per execution/audit combined, checkpoint aftereverycase, 20-minute cooperative limit perworker, cap200MB newartifacts. Notify user before starting. Disk guard stops on physical events; no GPU/Azure/network/install/contact/publication/reset. On interruption preserve partial artifacts; no silent rerun or resume override.

Next depends on results: a passing provisional-agreement canary still needs independent image/reading association before supervised claims; a failure stops this raw-context transfer branch without margin/contrast/width sweeps.
