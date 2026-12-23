# E403 — Finer timing qualifies; one float32 GPU chain fails

## Outcome

**H1 PASS, H2 FAIL, H3 NOT_RUN, H4 PASS.** Replacing only horizontal downsampling gives all32 unchanged TRAIN records enough necessary CTC positions. Numerical qualification nevertheless fails one of six GPU comparisons at its frozen tolerance, so timing and longer learning did not run. E402's temporal failure and blank decoding remain unchanged.

The new model keeps the same parameter structure and whole-image views. Its sequence time equals the view width. TRAIN row16 therefore has207 positions against minimum110, rather than the original103. This establishes necessary length feasibility, not recognition, a physical boundary or a native unit.

## Retained numerical controls

All nine complete synthetic chains and their losses, logits, input/logit/all parameter gradients are preserved. Two shape/parameter-count fixtures pass. Same initial weights and synthetic input values are used across CPUfloat64, GPUfloat64 and GPUfloat32; CTC runs on CPU at the chain's current precision. Targets include ordinary, repeated and empty sequences.

| Synthetic case | GPU64 maximum absolute difference | GPU32 maximum absolute difference |
|---|---:|---:|
| Width17, ordinary target | 4.441e-15 | 5.220e-7 |
| Width28, repeated target | 4.441e-16 | 3.515e-6 |
| Width41, empty target | 8.882e-16 | **1.86259e-4** |

GPU64 tolerance was1e-10; GPU32 tolerance was1e-4. The empty-target float32 chain fails in the output-bias parameter gradient. Its loss difference is4.328e-6, but a small loss difference cannot override the gradient gate. Empty-target denominator1, precision, tolerance and all cases remain unchanged; no case was dropped or rerun in a different precision to regrade H2.

The producer assertion stopped after retaining all comparisons/arrays, before the source-free timing step. Its guard took6.98seconds with no physical storage event. The original auditor assumed a completed timing/positive summary; it was preserved unused. A separately frozen negative-completion auditor independently recomputed all six maxima, every32 geometry record and local CPU CTC/logit-gradient diagnostics from the saved arrays. It confirms five comparison passes and one failure, and absence of timing/learning artifacts. Its guard took2.90seconds, clean. This is internal computational validation, not external replication or unrestricted GPU certification.

No real source pixels entered GPU, no manual image views, downloads, protected research values or native exposure. Source-free chain calculations ran on the existing GTX1070/Torch2.6 runtime. The planned memory target was not measured before the failure; no CUDA peak or long-training duration is claimed.

## Interpretation and next work

This comparison combines network and CPU loss precision, so it does not localize the failure specifically to GPU hardware or recurrent operations. Inspecting the existing qualified pixel-reader code shows a separate established policy of transferring logits to CPUfloat64 for CTC. A new diagnostic should compare loss/gradient arithmetic at identical saved logits, including the analytically simple empty target, before separately qualifying that mixed-precision policy. The failed float32-loss route stays failed; tolerance relaxation or removing its empty control is not an acceptable completion.

No known-script reading, native key, language or decipherment follows. Longer controlled learning remains conditional on a separately registered numerical policy and advance run notice.

## Plain-language explanation

**Question.** Does finer prediction spacing fix the short-sequence problem, and can the GPU reproduce the numerical controls?

**Approach.** I kept the handwriting views and answers unchanged, then compared CPU and GPU calculations on invented images and answers.

**Findings.** Every training line now has enough prediction positions. One lower-precision gradient check failed, so the run stopped before longer training.

**Limitations.** We have not localized that difference yet, and passing the spacing check does not mean the model reads handwriting. No Voynich decoding has occurred.

**Next step.** Isolate the loss calculation at identical inputs, preserve this failed route, and qualify a separately justified numerical policy before training longer.
