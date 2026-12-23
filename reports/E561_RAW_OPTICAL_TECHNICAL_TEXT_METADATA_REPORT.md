# E561 — Exposure metadata is present; band meaning remains unresolved

Four permitted fields are present in the saved raw TIFF prefix: Make, Model, DateTime and Copyright. P1 passes narrowly because Model explicitly includes `(0.9630 secs)`, beyond the filename. Make is MegaVision; the timestamp literal is2014:08:18 17:21:45. These are technical source strings, not independently verified historical facts. The selected fields do not resolve wavelength/filter identity or calibrate brightness across images. No ImageDescription or XMP field appears among these selected first-directory tags; no broader metadata-absence claim follows.

The copyright field contains seven spaces and a terminal NUL. It is not a license grant. The collection's imaging credit from E560 remains necessary documentation for future use. No code, XML or metadata instruction ran. No network request, figure, other directory or native pixel was opened.

Ten source-free fixtures pass. Exact entries, offsets and bytes are retained with a separate UTF8 text view that removes only terminal NULs. Every admitted text range ends before the declared pixel strip. Output was frozen before independent integer-directory/range/hex/UTF8 checks; all four fields agree. Physical disk guards are clean. The selected single-file scope cannot establish common exposure, registration, independence or physical interpretation of other bands.

## Plain-language explanation

**Question.** Does the raw image carry technical information that helps us interpret it?

**Approach.** We read only a few declared text fields from the already saved header, preserving their original bytes.

**Findings.** The file records camera information, a timestamp and an exposure of0.9630seconds. That helps document the source, but does not fully explain the lighting code in its filename.

**Limitations.** Different exposure times or processing can change brightness. A bright or dark mark across two images is not automatically a different physical ink. No image pixels have been studied here.

**Next step.** Acquire this one fixed raw image with bounded, preserved checkpoints, then check its geometry against our existing training-page scan. Broader band comparisons need their own source checks and frozen predictions.
