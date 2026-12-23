# E136: Perfect synthetic shape accuracy can coexist with blank-image false readings

2026-10-01. [Protocol](../experiments/E136_glyph_controls_protocol_v1.md), scores, summary, condition results, review, [verification](../results/E136/v1/validation.json).

## Fixed controls and primary failure

Four abstract shapes generated360factorial controls: five translations, three brightness offsets, two background textures and three stroke operations. Six blank controls combine the same brightness and texture factors. All templates, recipes, seeded textures and image bytes are preserved. These are artificial shapes, not Voynich signs, real handwriting or phonetic labels.

The primary safety prediction fails: three constant blanks are rejected, but all three textured blanks receive a shape assignment under every representation. The common gate rejects degenerate Otsu masks or fewer than30foreground pixels. Otsu can partition a noisy blank background into apparent foreground, so this gate does not certify actual ink.

|Representation|Correct nonblank/360|Wrong|Rejected nonblank|Blank false assignments/6|
|---|---:|---:|---:|---:|
|Raw grayscale|258|102|0|3|
|Median-background contrast|264|96|0|3|
|Centered binary, tight crop resized48x48|360|0|0|3|

No ties occurred in nonblank controls. No representation was selected for manuscript use. Centered binary handles these fixed nuisance changes very well, but its perfect score does not establish safe reading or reliable abstention. Its fixed resize also changes each shape's width and height independently; possible shape collisions require a separate control rather than an assumption of information preservation.

## Interpretation and correctness

Observation: a high known-class score coexists with false assignments on blank texture. Inference: nonblank classification accuracy and refusal of unsupported readings must be assessed separately. Hypothesis: preserving aspect ratio may avoid some resize collisions. No manuscript sign family, sound, language or translation follows.

Prelock correctness fixtures exposed clean templates, specified transformations and constant blanks; they were not the full factorial or noisy-blank endpoint. This is disclosed development information, not blinded prospective confirmation. Twenty-four fixtures cover deterministic generators, translation without wrap, stroke monotonicity, background-only noise, invariance and explicit ties/abstention.

Independent verification replays370image sources/templates,366feature/gate results,4,392distances and24factor summaries; all7,759 prior hashes pass. New source access, native text/images, fitting/tuning, GPU and Azure use are zero. Final26native test remains closed. All failures and all representations are retained.

## Next action

Test explicit normalization counterexamples: different bars can become the same filled square after independent width/height resizing. Freeze constructed unknown shapes and compare the original representation with an aspect-preserving alternative, while retaining blank safety failure. This is an information-loss control, not a threshold rescue or handwriting claim. [Next design](../experiments/E137_design_brief.md).

## Plain-language explanation

We gave the program simple artificial shapes where we know the correct answer. One picture-preparation method got every nonblank example right. However, it also invented a shape in every blank picture with paper-like texture.

That matters because a reader must be able to say that a crop contains no reliable sign. A perfect score on easy known shapes can hide that weakness.

Next we will check another possible problem: stretching every shape to the same box may make different shapes look identical. These controls help us build safer image analysis; they do not decipher any Voynich word.
