_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E436 — Usable TRAIN image and coarse annotation-frame agreement


The RGB image is 2412 × 2375, exactly the polygon's declared frame and the documentary prediction. Its SHA256 is `1a8d58339c9b0636ac8f471838caed1930eb85a693e6a475962d272755a17a6d`. The polygon SHA256 is `b2eb3b46c2ca10ae66eed7c7e818dc030e6d44947473c3268dec6108b39e390a`; its advertised Git blob and length match. The source contains 46 region entries, a geometry count rather than a count of letters or words. Complete physical group f85_f86/fRos remains TRAIN.

Region 1 was selected before acquisition. Its exact coordinate envelope is contained in the image. The fixed envelope-plus-39 crop, rounded outward, is [829,787,1608,1556], with no clipping. Its 779 × 769 RGB pixels equal that rectangle of the decoded source. Acquired source outputs and the crop plan were frozen before either view. No post-view geometry change or additional view occurred.

Observation: the whole sheet has circular illustrated regions with writing around and within them. The predetermined crop contains the central circular diagram and a horizontal fold crossing it. Inference: this coarse agreement makes the image a usable candidate for a separately registered coordinate audit. It does not establish exact polygon-to-ink agreement, because no annotation overlay was viewed, or convert any annotation into physical glyph truth.

All 21 geometry fixtures pass. The independent audit checks exact source hashes/roles, reconstructs the envelope and crop bounds using Decimal arithmetic rather than the producer's Fraction route, and compares crop pixels. Pillow decoding is shared; the visual interpretation is not independently verified. There were two ordinary GETs, no redirects, login or script execution. Producer body time was 2.91 seconds; acquisition/audit guards completed in 4.97/2.90 seconds with no physical storage events.

The original JPEG, polygon bytes, fixed context crop and view observations are preserved. E435's failed request remains intact. No new transcription, glyph count, semantic assignment, corpus feature, model update, native protected value, known-script protected value, GPU work, Azure resource, contact, publication or reset. Next: acquire only the pinned region-1 tracing and transform metadata, audit their coordinate definitions, then test physical alignment separately before considering unit hypotheses.

## Plain-language explanation

**Question.** Does the available manuscript picture match the coordinate system used by the published annotations?

**Approach.** We downloaded the picture and one fixed coordinate file. We checked their dimensions, then viewed the whole picture and one region chosen in advance.

**Findings.** The sizes match, and the chosen region lands on the central diagram. The picture is now available locally with its original bytes preserved.

**Limitations.** Matching the page is much easier than proving where a letter starts or ends. We have not verified the annotations against individual ink strokes or proved the picture's original scan history. No words have been translated.

**Next step.** Check how the tracing coordinates map onto this picture. If they align reliably, they can help us test competing ideas about the shapes of the script.

[Protocol](../experiments/E436_PUBLIC_IMAGE_API_FRAME_PROTOCOL.md), independent audit, exposure log.
