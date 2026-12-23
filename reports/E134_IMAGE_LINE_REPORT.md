# E134: Simple rectangular segmentation is not ready for image labels

2026-10-01. [Protocol](../experiments/E134_image_line_protocol_v1.md), fixed crops, all profiles, manual review, summary, [verification](../results/E134/v1/validation.json).

## Registered question and result

Do three fixed rectangles isolate a single line, allowing simple blank-column runs to serve as image word boundaries? The primary readiness prediction fails: zero of three crops is certified as a clean isolated line. Tall strokes from other lines enter all three rectangles; f16r also contains drawing ink. This is primed assistant review, not an independent annotation result.

Coordinates were selected exploratorily from already viewed training overviews, then frozen before numerical analysis. No crop or cutoff was changed to match a desired transcription. Three global Otsu thresholds are159,155,157; a column is active with at least two foreground pixels. All gap cutoffs8/12/20pixels are retained.

|Fixed line|Segments at8px|At12px|At20px|ZL segments|IT segments|
|---|---:|---:|---:|---:|---:|
|f15v.1|2|1|1|5|6|
|f16r.1|6|3|1|10|10|
|f16r.10|6|1|1|7|6|

The detected counts are unstable and must not be interpreted as actual words or letters. Foreground fractions are0.119530,0.137772,0.141326. Paper texture and unrelated strokes can contribute to active columns; this experiment does not independently attribute each numerical failure to a particular cause.

## Witness disagreements and limits

ZL writes final f15v.1 as opchordy; IT writes opchor.dy. On f16r.10 ZL separates dal[y:o],dal and records further uncertain space/ligature information; IT has dalydal and a different segment count. Both f16r.1 records mark drawing interruption, while ZL also marks an uncertain space. Exact raw records, annotations and witness identities are preserved. Matching a detector count to either witness would not certify its spaces.

The images and six line records were already exposed training/discovery material. These three selected lines are not a representative corpus sample or a blinded confirmation. We did not fit OCR, assign phonetic values, identify plants, inspect validation/test pixels or create certified training labels. Rectangle isolation and cutoff tuning on these examples are closed as a confirmatory route.

## Correctness and next step

Ten meaningful fixture tests cover half-open exact crops, invalid boxes, threshold ties/constant images, run endpoints, gap inclusion, weak columns, coordinate mapping and monotone counts. Independent verification replays three exact crops/thresholds, nine segmentation variants, all profiles and six original witness records; all7,694 prior hashes pass. Science correctness passes while the readiness prediction fails.

Next build a registered annotation schema that records drawing regions, neighboring ink, clipping, competing witness spaces and undecided regions separately. It must support geometry validation and review without silently creating labels from detector output. [Next design](../experiments/E135_design_brief.md).

## Plain-language explanation

We asked whether a simple picture-processing method could safely find words in three manuscript lines. It could not. Some tall marks belong to neighboring lines, a plant drawing crosses the text area, and changing the required gap width changes the number of groups the program finds.

The existing transcriptions also disagree on a few spaces. So a program that happens to match one transcription's word count would not prove it read the page correctly.

This is a useful failure: it tells us to mark uncertain regions explicitly before training an image model. Next we will build that annotation record while keeping both transcriptions and the original pictures. No word meaning or Voynich language has been established.
