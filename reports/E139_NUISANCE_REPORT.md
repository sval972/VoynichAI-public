# E139: Frozen visual transport misses the registered readiness requirements

2026-10-01. [Protocol](../experiments/E139_nuisance_protocol_v1.md), all scores, [summary](../results/E139/v1/summary.json), factor slices, example images, transport figure, [verification](../results/E139/v1/validation.json).

## Frozen transport results

Templates, both centered representations, foreground gate and E138cutoff460/4096 remain unchanged. The registered new grid combines rotations, shear, blur, ink contrast, background texture and background slope:864known-class controls plus six blank controls. No method/cutoff was fitted to this grid.

|Representation|Correctly accepted/864|Wrongly accepted|Rejected or tied|Blank rejected/6|Primary requirement|
|---|---:|---:|---:|---:|---|
|Old independent-axis resize|528 (61.1111%)|0|336|4|Fail|
|Aspect-preserving resize|774 (89.5833%)|0|90|6|Fail|

The primary prediction required both methods to correctly accept at least90% and reject all six blanks. Both fail individually and jointly. Aspect preservation narrowly misses the known-class requirement: at least778correct accepts are needed;774is four short. Rounding89.5833% to90% would not change the registered outcome. Its6/6blank refusal is useful only for this fixed set. All rejection/wrong outcomes and all factor slices remain available.

Five image hashes duplicate E136source pixels: four intentional clean-template baselines and one constant blank. Thus this is a new nuisance-combination grid with retained baseline duplicates, not870entirely novel images. Artificial truth classes and engineering fixture exposure are explicit; no statistical population error bound or handwriting-generalization claim.

## Interpretation and scope

Observation: aspect preservation handles this grid substantially better, while both miss the joint readiness threshold. Inference: strong scores on the original nuisance set did not guarantee transport. This does not establish that all image models fail. E137unknown-shape false assignments and E138score overlap remain unresolved; passing a blank subgroup cannot erase them.

No manuscript sign, phonetic value, allograph, language or botanical identity is accepted. These controls do not justify applying a selected classifier as an automatic Voynich reader. Same-grid threshold, transformation or subset tuning is closed as a confirmatory route.

## Correctness and preserved history

Fifty-one science fixtures pass. Independent replay verifies870images/gates,6,960distances,1,740decisions,38factor summaries, five baseline duplicates and8,218prior artifact hashes. Both figures were viewed. Source bytes, failed predictions and sealed earlier code are unchanged. No new native image/text, source download, GPU, Azure or long job.

Earlier source-image work remains relevant: E033/E034localized fixed terminal examples with documentary foliation/protective masks; E045preserved competing-tail ambiguity and a mapping failure; E100showed that retained known-script ALTO String elements contain whole lines and can retain editorial markup. New E134–E139controls add explicit segmentation/normalization/refusal diagnostics; they do not replace those source-guided reviews or certify their visual judgments.

## Next action

Create an internal, source-checked methods note consolidating the image-control evidence and earlier visual limitations. Distinguish known-class success, source-layout isolation, information preservation, unknown-input refusal and fresh-grid transport. Review the next known-script benchmark against existing source/transcription policy gates before acquiring or labeling more native glyphs. [Next design](../experiments/E140_design_brief.md).

## Plain-language explanation

We kept the picture-comparison methods unchanged and gave them new distortions: small rotations, slants, blur, lighter ink and uneven backgrounds. Keeping proportions works much better than stretching everything, but it still falls just below the rule we set before the test.

The better method got774of864shapes right while refusing the rest; it needed778to reach90%. It also rejected all six blank examples. Those results are useful, but the earlier unfamiliar-shape false matches still matter.

Next we will gather these findings into a clear methods note and plan a benchmark using known writing with traceable pictures and transcription. We have improved our checks for misleading matches; we have not deciphered a Voynich word.
