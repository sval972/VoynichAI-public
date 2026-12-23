_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E033 — Image audit preserves real exceptions to the r/m line preference

2026-09-20. Completed bounded source-guided pilot. Seven of ten frozen cases reviewed; three mapping failures retained. No corpus correction, independent paleographic adjudication, allograph identity or decipherment claim.

## Plain-language explanation

Our previous model predicted some r/m spellings a little better when it knew a word’s position on a line. This time we inspected actual manuscript images to see whether selected successes and failures depended on obvious reading or boundary mistakes. The letters r and m are transcription labels, not decoded sounds.

**The selected failures should stay in the evidence.** On f24r and f111r, the token transcribed with final m visibly has more writing after it on the same line. Both transcriptions agree on those complete lines. A comparison case on f58r also shows an interior m-like ending. These are consistent with a positional preference that has exceptions, rather than a strict “m only occurs at line ends” rule.

The selected spelling **dam** occurs inside a line on f24r and at a line end on f22v. Its terminal mark has a looped head and curved descending stroke in both inspected examples. This is a useful visual comparison, but it does not tell us what the word means or whether r and m represent one sound. The earlier statistical inventory already contained nonfinal examples; this pilot is source-guided visual corroboration, not discovery of a new universal rule.

**Three important cases could not be reviewed reliably.** Their page names refer to parts of foldouts or combined photographs. We kept them unresolved instead of choosing easier replacements. They include the largest model improvement and the m member of a planned r/m pair. That missing comparison limits what we can conclude.

The next step is to resolve those three exact image mappings using documented folio conventions. No language, Hebrew reading or juniper identification follows from this study. No long model training, GPU or Azure service was needed.

## Frozen design and access

The [protocol](../experiments/E033_image_audit_protocol_v1.md), [registration](../data/metadata/E033_preregistration.json) and ten-case freeze all precede acquisition of new pixels. Selection uses the 782 eligible original r/m events in the E032 primary ZL strict matched ALL_EVA view. The sources are preserved separately; token indices are never presumed aligned across differing word divisions.

Four diagnostic slots target the worst f24 event, worst event outside f24, greatest positive gain, and a hashed whole-locus source disagreement. A two-case pair shares a literal prefix and has exact witness text agreement and standalone compatibility. Four further cases are chosen by a fixed hash within the interior/last × r/m cells, independent of score and image availability. All ten selected occurrences are distinct. These purposive and stratified cases do not estimate manuscript-wide error rates. The reviewer knows the model scores and candidate readings.

The existing metadata has 213 canvases. Of 87 page identifiers in the strict matched frame, 64 have unique exact ordinary-folio labels; 23 do not. No existing automated token-to-pixel coordinates cover the panel. Seven selected pages mapped exactly and downloaded successfully from the pinned original-image URLs: 16,041,836 bytes, about 16.0 MB, in 15.85 seconds. No image request failed. The three non-exact mappings received no pixel request and no substitute.

Image attribution: *Cipher manuscript (Voynich manuscript), Beinecke MS 408, Yale University Library*. Yale’s [reuse policy](https://library.yale.edu/policies/reuse) links its public-domain open-access policy while retaining responsibility for assessing reuse. The pinned manifest has a provider statement but no top-level rights URI. Images are local research copies and are not labeled CC0 or externally published. [Access note](E033_SOURCE_ACCESS_NOTE.md) preserves web-reader failures on catalog/old policy endpoints and the successful current policy lookup.

## Every selected case

Gain is saved BASE loss minus LINE loss for this one original token, in bits. It is not the whole-folio average. Positive favors LINE; a hash-selected comparison may have any sign.

| Slot | Selection | Locus / token | Position | Token gain (bits) | Outcome |
|---|---|---|---|---:|---|
| D1 | worst_f24 | f24r.16 / dam | interior | -1.104337 | Source-guided candidate localized |
| D2 | worst_outside_f24 | f111r.1 / am | interior | -1.350497 | Source-guided candidate localized |
| D3 | largest_gain | f85r1.12 / am | last | 0.876726 | Unresolved composite/foldout mapping |
| D4 | locus_witness_disagreement | f102r1.14 / daor | interior | 0.000000 | Unresolved composite/foldout mapping |
| P1 | same_base_interior_r | f20v.4 / or | interior | 0.061628 | Source-guided candidate localized |
| P2 | same_base_last_m | f86v5.27 / om | last | -0.263034 | Unresolved composite/foldout mapping |
| C1 | score_independent_interior_r | f100r.26 / olchor | interior | 0.000000 | Source-guided candidate localized |
| C2 | score_independent_interior_m | f58r.3 / ytam | interior | -0.378512 | Source-guided candidate localized |
| C3 | score_independent_last_r | f69r.1 / sar | last | 0.010576 | Candidate localized; terminal glyph unresolved |
| C4 | score_independent_last_m | f22v.8 / dam | last | 0.312787 | Source-guided candidate localized |

The operational coverage gate passes: seven localized candidates, including D1/f24, both endings and both line roles. This gate only establishes review coverage; it does not certify glyph readings. The exact same-base pair is incomplete: P1 is or on f20v, while P2 om on f86v5 remains unviewed. The greatest-gain case D3 f85r1.12 is also unavailable. Therefore the pilot cannot certify the imagery behind the strongest positive result or adjudicate the selected r/m pair.

The score-independent C3 last-r case is localized as the final group on the first straight row of f69r, but its clustered terminal strokes do not support an independent a/r segmentation judgment here. Its two sources disagree earlier in the line (qokeeyshdy versus qokeeashdy), not on the selected sar string. D4 likewise selects a whole-locus disagreement: the sources split chos.s.or versus chos.sor later in the line, while both spell the selected token daor. Neither selection is evidence of a disputed r/m character.

## Visual observations and their limits

### D1: f24r.16 — dam

Third visible row in D1_context (first is partial); the five groups correspond to sham / okeal / dal / dam / dal. interior: a distinct following dal group remains on the same baseline before the illustration.

The candidate dam ends in a looped head with a descending curved stroke. Adjacent dal endings have different compact angular strokes. This is a shape description, not a sound assignment. Candidate separated from neighboring groups by visible gaps; original linguistic word boundaries remain unproven.

Limit: Illustration is near the rightmost following group; no obvious obstruction of the candidate terminal stroke. candidate localization clear from five-group sequence and adjacent rows; transcription interpretation provisional.

Original-pixel context · Original-pixel detail

### D2: f111r.1 — am

First manuscript text row; terminal neighborhood ror / am / shey matches both source strings. interior: shey visibly follows am before the right side and folio numeral.

The candidate am has a dark, thick loop/shoulder followed by a long descending curved stroke. Thickness is visible; no different hand or abbreviation is inferred. Visible spaces on both sides; am and following shey are distinct groups.

Limit: Thick ink at terminal head; descent approaches the next line. No clear loss of the character. candidate localization clear from top-line sequence; glyph interpretation provisional.

Original-pixel context · Original-pixel detail

### P1: f20v.4 — or

Short fourth row of first paragraph, sho / or / aiin / shol / daiin; upper preceding full row retained. interior: aiin, shol and daiin continue after the candidate or.

Small round o-like mark followed by a taller hooked/angular terminal stroke. The paired om case P2 is unavailable, so no image-pair equivalence test is possible. Gaps before and after candidate visible.

Limit: No obvious damage obstructs candidate; short-row alignment follows complete group sequence, not ordinal alone. candidate localization clear; glyph identification based on source-guided inspection, not independent reading.

Original-pixel context · Original-pixel detail

### C1: f100r.26 — olchor

Penultimate row of lower text block. yaiin / chekeey / chol / cholody / chos / olchor / qokeol / okeeol / cheols / al; prior and following rows partly retained. interior: qokeol and subsequent groups visibly follow the candidate.

Candidate olchor ends in a hooked terminal stroke rising above its low connecting strokes; no clean isolated glyph segmentation is imposed. Separating gap after candidate visible; narrow adjoining glyph strokes inside the token remain source-guided.

Limit: No clear damage at terminal mark; adjacent rows and long looped strokes require care. line and candidate localized by sequence; exact glyph segmentation provisional.

Original-pixel context · Original-pixel detail

### C2: f58r.3 — ytam

Third row in upper paragraph, ykechod / dalaldam / ytam / choty / otchy / otaly / shoty / s. interior: several same-row groups follow ytam.

Candidate ytam ends in a small looped head and curved descender, visible in the original-pixel detail. A neighboring word also has a descending terminal, without implying same linguistic role. A visible gap precedes following choty; candidate identity supported by gallows and neighboring sequence.

Limit: Adjacent descenders and next-row ascenders approach one another; the selected terminal is visible. candidate localization clear from upper-row sequence; glyph interpretation provisional.

Original-pixel context · Original-pixel detail

### C3: f69r.1 — sar

First straight prose row above circular diagram. Last groups ol / ot / otal / sar locate the selected terminal token. last: blank space follows the last candidate group on this straight row.

The terminal sar group is compact and irregular, with clustered dark short strokes and a raised hook. The precise a/r boundary and terminal shape cannot be independently adjudicated here. Last-group location clear; within-group segmentation uncertain.

Limit: Irregular dark strokes at terminal group; do not smooth or correct them. ZL/IT difference qokeeyshdy versus qokeeashdy occurs earlier in the locus, not in the selected sar string. line and last candidate group localized; terminal-letter reading unresolved.

Original-pixel context · Original-pixel detail

### C4: f22v.8 — dam

Row qotchy / cthy / qokol / daiin / dam, below preceding row and above next gallows-heavy row. last: dam is the last text group before the plant/blank area on its baseline.

Terminal dam has a looped head and long curved descending stroke. Its shape is compatible with the source label m; that does not establish common sound with r. Gap from preceding daiin visible; no following same-row text before illustration.

Limit: Plant stems are close to the right and ascenders below are close to the tail; candidate remains visible. Line-end means text-row end, not physical sheet edge. line and candidate localized; source-guided glyph reading provisional.

Original-pixel context · Original-pixel detail

### Same recorded spelling in different line positions

D1/f24r: interior dam, with another dal group following on the same baseline. The final stroke is visible near the center of the detail.


C4/f22v: line-final dam before the illustration. A line ending is the end of the text row, not necessarily the physical page margin.


These rectangles preserve original pixels; differing camera/page scale, ink density and handwriting are not normalized away. Both readings are source-guided and remain subject to independent paleographic review. No missing strokes have been reconstructed. The comparison was noticed within the frozen panel, not used to select or replace cases.

## Exposure, failures and scientific interpretation

All selected principal folio groups belong to the frozen training split. Recto overviews show folio numerals 24,111,100,58,69 matching metadata; verso identities rely on exact-label provenance and layout/text correspondence rather than a visible numeral. Metadata identity and source-guided line localization are different from independent glyph reading.

Whole-page scans also show narrow unidentified neighboring-page/gutter fragments. Their physical identifiers and split membership were not established; they were not transcribed, tokenized, aligned or included in statistics. The visual exposure ledger records this incidental exposure. No main-holdout text computation occurred, no split was reassigned, and no assertion that every displayed pixel was previously unexposed is made. Future composite-image work must check every included physical surface before viewing.

The image display helper failed because of the Windows sandbox helper. The first base64 transfers of large previews were truncated and no visual interpretation used them. Separately recorded 800-pixel JPEG overviews were used for navigation; all 14 evidence rectangles are exact, unenhanced original-pixel crops. The overview helper’s initial direct-script invocation had an import error before output; running it as a project module succeeded. No selection, source bytes, experiment outcomes or case replacements changed. These are operational issues, not failed image acquisitions.

Observation: selected interior m-like terminal shapes occur before further same-line writing; selected line-final examples and some r-shaped terminals are also visible. Inference: the inspected failures do not support a simple correction of their line-role labels to eliminate exceptions. This does not prove every transcription correct or explain the statistical improvement. Shared-letter allography, separate letters/suffixes, abbreviations, flourishes and template mechanisms remain possible. H009 stays unresolved as an identity claim; H010 and H011 receive no direct evidence. This small unblinded pilot has no new novelty claim, prevalence estimate or significance test.

No original transcription or E032 model was modified. E033’s three mapping failures and C3’s glyph uncertainty remain evidence. [E034 design](../experiments/E034_design_brief.md) limits the next task to documenting and testing the three frozen composite mappings, with safeguards for neighboring held-out surfaces. E029 remains preserved/deferred.

## Verification and artifacts

All eight selection tests pass, including ties, score-independent comparison selection, missing strata, input-order invariance and duplicate-slot preservation. Independent reconstruction checked all 782 frame events, every slot and rank, source strings, saved score differences, fold membership and exact canvas mapping. It checked all seven original JPEG hashes/dimensions, preview provenance, fourteen crop rectangles and byte-for-byte decoded pixel equality with the corresponding originals. Record consistency and operational gates pass. The 481 earlier unique hash entries remain unchanged. Verification took 3.44 seconds.

**These checks do not independently verify visual judgments.** They establish which evidence was selected and displayed, and that the original pixels are preserved. Human expertise and a genuinely independent review remain necessary for stronger paleographic conclusions.

Evidence: selection and original source strings, acquisition, crop coordinates, visual judgments, [independent validation](../results/E033/v1/validation.json), test log, final artifact seal. Image bytes remain in the ignored local cache, with versioned hashes and URLs; retain that cache with the project. Nothing was published or sent to another person.

Read-only verification:

```powershell
python -m unittest tests.test_image_case_audit -v
python tools/verify_image_case_audit.py
```

The selection/acquisition helpers refuse to overwrite their saved outputs. New sampling or mappings require a new registered version; do not rerun those helpers over the frozen case panel.
