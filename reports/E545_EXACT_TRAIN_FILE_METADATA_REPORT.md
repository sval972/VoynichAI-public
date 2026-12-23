# E545 — Exact first TRAIN raster bytes and metadata

The complete bounded archive inventory has 462 effective headers/1,961,416,297 declared regular-file bytes. Exactly one frozen declared route matched the preselected f1r/image210 file. Its 7,824,904 bytes were copied to a separate local file without arbitrary tree extraction or image pixel decoding. Independent stream comparison confirms byte-for-byte identity/SHA256 `edef6f67bcf93fb7b39528e7498cf2bbf2852c5fc5bfdf267b38f09fd7bfff26`. Source dimensions, orientation and format were inspected as metadata only.

P1 exact unique declared route: PASS. P2 original single-frame metadata gate: **False**, header status **REFUSED_MULTIFRAME**. This result is preserved without relaxing the original rule. The separately documentation-motivated E546 fixed-frame-zero policy was frozen and qualified before these native headers; it is an explicit subsequent alternative, not a retroactive regrade. Pixel/frame correspondence and annotation/unit interpretation remain unverified here.

The source-free qualification passed32fixtures. Source binding preceded archive access; each stage's outputs were frozen before audit. Header audit independently checks effective records, path safety, size/count bounds and exact route selection. Selected-file audit independently compares archive/copy bytes and, where supported, raw classic-TIFF dimension/orientation scalars. Shared Python tar/gzip primitives are disclosed; unsupported scalar-parser scope is explicit. No native text, other image payload, OCR, annotation graph/category, protected pixel, transform, GPU or Azure use. All guarded stages closed without physical storage events.

## Plain-language explanation

**Question.** Is the file we selected really the exact file named by the annotation metadata, and is its packaging compatible with our rules?

**Approach.** We checked the archive's file list, copied only the fixed training image, and compared its bytes independently before inspecting its technical headers.

**Findings.** The exact named file is now available and verified. The original technical acceptance result above remains recorded, including any refusal caused by multiple image levels.

**Limitations.** Matching a filename and dimensions does not prove where a box lands or that its contents constitute one character.

**Next step.** Apply the separately frozen fixed-base-frame rule and compare that frame with the primary Yale page before viewing the annotation crop.
