# E034: documentary crosswalk and bounded review of the three missing E033 cases

Frozen 2026-09-21 before new target-image pixels. E033 cases and results remain unchanged. This is a source-guided mapping audit, not independent paleography or new statistical prediction.

## Plain-language explanation

The transcription guide explicitly links the missing panels to Yale scans, including left-to-right order in two composite photographs. We will verify those links and inspect only the three original cases, retaining any failure. Completing the pictures does not establish what the signs mean.

## Prior documentary evidence

Pinned IVTFF_format.pdf page12 Figure2 was visually inspected using Poppler. It distinguishes f85r1/r2 and f86v3/v4/v5/v6; the Rosettes side is a separate logical page. Maintainer q14 and q19 HTML copies and checksums are in E034_document_sources.json, obtained before this protocol. The q14 guide links f85r1 to child_oid1006228, and f86v5 to1006230 with f86v5 then f86v3 left-to-right. The q19 guide links f102r1 to1006251 with the f101v1 portion, f102r1 and f102r2 left-to-right. These are direct source crosswalks, not inferred from token appearance. They match pinned Yale canvas IDs and labels.

## Frozen correspondences and split gates

Exactly these cases, with no replacements:

- E033 D3 f85r1.12 final am -> canvas1006228, 2775x3745. Guide gives the whole ordinary-page scan. Because the adjacent physical leaf f84 belongs to validation, never display the full scan: the initial viewing envelope is [500,150,2600,3600] original pixels, excluding the gutter/outer borders. This envelope is a conservative display mask, not an independently measured folio boundary. Stop rather than widen it if context remains insufficient. Masked original bytes may be cached, but only pixels inside the envelope can enter overviews or crops. No neighboring text transcribed.
- E033 P2 f86v5.27 final om -> canvas1006230,4897x3788; documented left panel f86v5, right panel f86v3, both in training group f85_f86. Initial permissible envelope [0,0,4897,3788]. Map the left text panel against documented order/layout before target reading.
- E033 D4 f102r1.14 interior daor -> canvas1006251,8176x3864; documented f101v1 portion, f102r1, f102r2 left-to-right. f101v1 maps to the existing whole-folio f101v transcription identifier; f101 and f102 are both train. Initial permissible envelope [0,0,8176,3864]. Identify middle panel against documented order/layout before target reading. No inference that the whole-locus spacing disagreement concerns the selected r/m mark.

Save exact canvas URLs, IDs, dimensions, documented surfaces, frozen split assignments, envelope coordinates and source anchors in a timestamped mapping manifest before acquisition. Abort a case if its declared surfaces do not resolve uniquely to train, if canvas/source links disagree, or if image dimensions differ. Unknown or held-out surface cannot silently pass. The f85 display-envelope restriction remains even though its selected main page is train. Incidental edge fragments elsewhere must be disclosed without transcription, alignment or statistics, and must not cause split reassignment.

## Execution bounds and review

Three advertised original JPEGs, <=30MB each /90MB maximum; <=2 attempts per URL; no alternative image sources or authentication workarounds. Expected download/CPU work under five minutes and typical total under20MB; no GPU/Azure. Preserve requests/failures, image hashes and dimensions. Original cache is local and ignored by Git, with hashes versioned and attribution to Cipher manuscript (Voynich manuscript), Beinecke MS408, Yale University Library. Retain E033 rights assessment; no external publication.

Produce only masked envelope overviews (scaled viewing aids). Up to four exact source-pixel rectangles per case inside its envelope, including panel-localization/context/detail attempts. A panel-layout crop can precede token-localization crops; document the sequence and do not claim blinding. Freeze derived panel coordinates once visually localized, before inspecting the target token detail; those coordinates are a new visual localization inference, separate from the documented panel order. Match line start/end/neighbors; ordinal line numbering alone is insufficient. Keep every attempted crop.

Record page/panel, locus and token localization separately from terminal-glyph and word-boundary judgments. The reviewer knows original spellings and scores. For D4 preserve ZL chos.s.or versus IT chos.sor and avoid forcing a spacing verdict. For P2 compare only with preserved E033 P1 or when om is localized; no shared-sound inference from similar prefixes. For D3 preserve earlier source disagreement dlar/dxar outside final am. No original corpus edit, E032 retuning, new statistical claim or translation.

Operational success: all three documented crosswalks verified; report separately how many target loci/tokens are actually localized. A missing or visually uncertain case remains missing/uncertain and is not an experiment crash. No further mapping search after fixed three scans/four rectangles per case. Completion of this bounded audit is allowed with failures. Independent reconstruction checks source anchors, case IDs, split gates, pre-pixel timestamps, acquisition hashes, envelope containment, exact crop pixels and record consistency. Tests cover nontraining/unknown surfaces, aliases, duplicate canvas IDs and invalid/out-of-envelope rectangles. Hash checks cannot validate visual interpretation.

## Next scientific decision

If all target cases localize, close the mapping detour while retaining all visual uncertainty and plan a separately frozen test separating general line-position preference from recurring-base-specific choice. If gaps remain, document them and stop the mapping search at this budget; no open-ended alignment project. Such a prediction comparison would not prove allography and must preserve original strings, new-base backoff, prior scores and all negative outcomes. E029 and H010/H011 remain separate branches. Every report includes plain-language explanation; prior seals remain intact.
