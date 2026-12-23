# E2416 | What does a marked row mean?

21 December 2026 · Measurement record. The question concerns how the available ZL transcription records uncertainty, conditional on an eligible IT line. The outcome is whether the ZL row has **any** top-level comma in its stored boundary sequence.

## Provenance

The [earlier source audit](../paragraph_distance/provenance.md) documents IT 2a (2 February 2023, derived from Takahashi's 1999 reading through the Landini–Stolfi interlinear) and ZL 3b (13 May 2025, revising and extending Zandbergen's part of LZ/EVMT). Both use IVTFF 2.0 and EVA conventions. Zandbergen worked on both. This lineage and shared locations do not supply two independent physical assessments. Input version digests and [layout pins](../../tools/sheet_pair_layouts.py) bind the existing development representation. No new transcription or physical inspection.

The retained specification, format 2.0.1, document 2.0.2 §6.7, distinguishes a confident period from a comma for a relatively small, doubtful gap without an intervening drawing. The two drawing markers imply separation, with the tilde form also signaling vertical misalignment. These are format semantics. They cannot establish how consistently earlier editors used or converted them.

|Field|What survives in the [conversion](../../src/corpus/ivtff.py) and reader|What remains unknown or unavailable to prediction|
|---|---|---|
|Ordinary separators|Top-level periods and commas become certain and uncertain boundaries. Punctuation within alternative readings or ligatures stays inside its segment. Formatting whitespace is removed. The recorded source line interval survives wrapping.|No physical gap measurement, confidence scale or preferred word division. No location of a ZL mark enters IT features.|
|Editorial interventions|Inline annotations survive separately. Drawing interruptions introduce a period in the cleaned stream but carry an exclusion flag. Paragraph indicators leave no letters there. Recognized truncation comments flag a line.|A cleaned period alone need not be an independently observed gap. Structural vetoes take precedence over marks.|
|Unclear signs|Question marks, bracketed alternatives, ligatures, rare codes, uppercase and nonplain forms trigger flags. Alternative readings can be recorded separately. Empty segments are flagged. An absent strict sequence can trigger the short-token exclusion even for a long line.|No imputation or forced choice. A damaged but unmarked ZL row remains negative if admitted. Counts of exclusion flags overlap.|
|Linked loci|Locators =, ~, & and / flag the current and previous numbered loci as linked. Original numbering and side are retained. Source intervals order IT rows on the face.|A record is not necessarily one historical baseline. No reconstruction of hidden links or inferred continuations.|

The recorded ordinary layout has 0 marked IT rows out of 2,978 and 1,273 marked ZL rows out of 2,979. This asymmetry prevents a symmetric reverse comparison. It cannot tell whether the earlier witness saw no ambiguous gaps or simply recorded them differently. The literal match between editions, the number of ZL words and an actual physical boundary are never assumed. A positive prediction could reflect shared sign conventions, layout, segmentation, or common damage. A negative one cannot justify ignoring exclusions.
