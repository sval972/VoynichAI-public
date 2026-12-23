# E135: Review geometry now preserves uncertainty without creating OCR truth

2026-10-01. [Protocol](../experiments/E135_image_annotation_protocol_v1.md), frozen annotations, annotation lock, review overlay, [verification](../results/E135/v1/validation.json).

## Completed record and scope

Three previously exposed training lines now have source-linked annotation records: original image hashes/dimensions, half-open coordinates, exact references to six separate witness records, and sixteen candidate regions. The thirteen overlapping uncertainty regions comprise neighboring-line ink, drawing interruptions, disputed boundary vicinities and possible clipping. Actual annotations were frozen before rendering.

The schema rejects certified image labels, masking permission, unknown fields such as character labels, unsupported pages/splits, missing witnesses, duplicate IDs and out-of-bounds geometry. Both transcriptions remain visible separately. Candidate regions are broad primed-assistant review aids, not exact stroke ownership, word boxes or independently certified labels. They can overlap deliberately; no ink was discarded.

The engineering readiness prediction passes: source geometry, overlapping uncertainty and both witness readings can be retained without being promoted to OCR truth. This is a tooling milestone, not evidence for a particular reading or language. No detector cutoff was retuned, no original image was replaced and no phonetic/botanical label was accepted.

## Correctness and limitations

Twenty-two fixtures cover the new schema and existing image-coordinate/segmentation code. Independent verification checks three source-linked lines, six exact witness records, sixteen region bounds and thirteen overlaps. All pixels outside drawn annotation borders equal their original crops, and the combined review image contains the exact three panels. All7,733 prior hashes pass. The original files and E134 failed results remain immutable.

The validator proves that records are internally consistent, not that an annotator placed every region correctly. No independent reader has reviewed these broad regions. The project still needs precise, uncertainty-preserving glyph/word delineation before a manuscript image model can have defensible training targets. Final26native test stays closed.

## Next action

Before applying visual-distance methods to manuscript marks, run known-answer synthetic shape controls with fixed nuisance transformations and explicit blank-image rejection. A method that clusters paper texture or forces every blank crop into a glyph class must not be treated as a reliable reader. [Next design](../experiments/E136_design_brief.md).

## Plain-language explanation

We built a way to mark troublesome parts of the pictures while keeping the original scans and both transcriptions. The colored boxes point to nearby uncertain areas: another line's strokes, a plant drawing, a disputed space, or a possibly cut-off mark.

These boxes do not say which character or word is correct. The checks confirm that coordinates and source links are consistent and that the annotations do not erase the picture. A separate reader would still need to judge the handwriting.

Next we will test picture-comparison methods on artificial shapes where the correct answer is known, including blank textured backgrounds. That lets us discover misleading image matches before relying on them for Voynich.
