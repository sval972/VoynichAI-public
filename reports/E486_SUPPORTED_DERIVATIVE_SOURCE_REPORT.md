# E486 — One derivative passes; the second is retained with a one-pixel width discrepancy

P1source/fixture checks pass. P2both-source readiness fails under the exact4000width gate: first fixed Śāradā leaf returns4000×3604 and passes; second fixed Jainanāgarī leaf returns3999×2435 and is NOT_READY under that gate. Original producer assertion/refusal retained, no retry or changed leaf/size. Both HTTP200JPEGbodies are preserved, total6,088,230bytes. [First image request](https://iiif.bodleian.ox.ac.uk/iiif/image/12d7922f-ef8d-4f3b-86f9-2faf0bd2cb87/full/4000,/0/default.jpg), [second image request](https://iiif.bodleian.ox.ac.uk/iiif/image/f0c1a23b-1eb2-4b2f-a8b8-903f833c8dcb/full/4000,/0/default.jpg).

Eight fixtures pass. Frozen before independent audit; the accepted source's14,416,000RGBpixels match OpenCVexactly. A separate outcome-informed failure diagnostic checks the refused source's actual header and9,737,565pixels independently; its pixelhash agrees across decoders, but it remains refused by the original size gate. Shared libjpegbackend possible. This is source representation quality, not handwriting/word truth. No visualinspection, source-coordinate transfer or letterclassification.

Acquisitionbody11.27seconds/guard13.07seconds; both audits approximately3seconds, no physicaldiskerrors. TwoGETs/no redirects, no protected/native text or modelchanges. Images are server-resampled derivatives; original full-resolution sources remain unavailable under E485. Tentative historical date, damaged first leaf and second primary-text-role uncertainty persist. H012untested. A later coarse visual-only protocol can inspect the exact saved raster dimensions without pretending that they satisfy the4000width gate or adopting a precise source-coordinate map.

## Plain-language explanation

**Question.** Can we obtain the library's supported smaller versions of the fixed pages?

**Approach.** We requested the same pages at4000pixels wide and verified their sizes and saved pixels.

**Findings.** One meets the exact size rule. The other is one pixel narrower, so the original check rejects it; its actual image is intact and preserved.

**Limitations.** Neither is full-resolution, and we have not inspected the writing. A later visual check must use actual dimensions and keep the original rejection visible.

**Next step.** Inspect only these fixed rasters for coarse page/writing features, with no language or character meanings inferred from resemblance.
