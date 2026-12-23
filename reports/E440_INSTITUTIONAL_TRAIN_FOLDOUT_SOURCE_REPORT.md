# E440 — Institutional TRAIN foldout source preserved at higher resolution

I1–I3 pass. The fixed Yale metadata and image requests acquired 12,712,503 bytes: 918-byte service metadata and a 12,711,585-byte JPEG. Fresh metadata, old canvas dimensions and decoded RGB image agree at 7925 × 7268. No image was manually viewed or annotation transferred. The institution's currently served image is preserved; it is not asserted to be the original photographic file or automatically bound to author tracings.

Source selection uses the unique existing canvas label “85v and 86r (foldout)”, index157/canvas1006231, complete physical group f85_f86 TRAIN. Six selector fixtures reject role changes, ambiguous/near labels, altered dimensions and wrong canvas/image/service identities. Two fixed ordinary GETs, zero redirects, no alternate service/size, retry, authentication or other page. Native and known-script protected values remain closed.

JPEG SHA256 `4b08afeee514691b0a511099ca299aed544d6fd1782b7dee8df163dfc06354ed`; decoded native-mode pixel-byte SHA256 `3ce42e48e1fbc563a6679d5d7665e62642974902cacfeaed4bfb648884956607`. Acquired source outputs were frozen before the independent audit. It rechecks exact bytes, selected identities and roles, service dimensions and a separately decoded pixel checksum. Pillow decoding is shared; checksum agreement establishes reproducibility of the declared decoding path, not image history or paleographic truth.

Observation: the institutional image contains 57,598,900 pixels, compared with 5,728,500 pixels in the current author-viewer image. Width and height scale ratios differ (7925/2412 versus7268/2375). Consequently simple uniform scaling of author coordinates is unsupported. More pixels may make details inspectable, but this acquisition does not establish frame alignment or correct letter boundaries. E439's unknown correspondence remains unchanged.

Producer body2.96seconds; acquisition/audit guards4.95/2.92seconds, no physical storage events. Original institutional JPEG, service metadata, image binding and exposure log retained. No source resize/crop/enhancement, manual view, OCR, native linguistic feature, glyph label, model update, GPU, Azure, contact, publication or reset. Existing witnesses/tokenization/role ledgers unchanged.

Next: qualify a fixed image-registration procedure with known geometric positives and wrong-image/ambiguous controls before fitting the two TRAIN images. Only a separately frozen and checked frame relation may guide a later higher-resolution physical view; a fit would still not certify the annotations as letters.

## Plain-language explanation

**Question.** Can we obtain a more detailed picture from the manuscript's holding institution?

**Approach.** We selected the same training foldout from Yale's existing catalogue metadata, downloaded its fixed image and checked the exact file and dimensions.

**Findings.** The image is preserved locally at 7925 × 7268 pixels, with about ten times as many pixels as the viewer picture. The download and disk checks passed.

**Limitations.** The pictures have different proportions. We cannot simply enlarge the old annotation coordinates and assume they point to the same strokes. More detail is useful, but it is not a decipherment.

**Next step.** Test the image-matching calculation on examples whose true geometry is known, then use it to check how these two pictures correspond.

[Protocol](../experiments/E440_INSTITUTIONAL_TRAIN_FOLDOUT_ACQUISITION_PROTOCOL.md), independent audit, institutional [image service](https://collections.library.yale.edu/iiif/2/1006231/info.json).
