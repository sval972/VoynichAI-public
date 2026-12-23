_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Visual-match controls for manuscript research: geometry, information loss and unsupported readings

Internal methods note, version0.1. VoynichAI,2026-10-01. Preliminary synthesis of E134–E139 with earlier source-image work. This is an unpublished research record. Original authorship, novelty, broader prior art, independent paleography and publication readiness remain unresolved.

## Abstract

A visually close image match can be created by source-layout contamination, preprocessing information loss or a classifier that always chooses a known class. We document these distinct failure modes with fixed training-image rectangles and reproducible artificial shape controls. Perfect recognition of known synthetic shapes coexists with false labels on textured blanks. Independent-axis resizing creates exact matches between different source shapes; aspect preservation removes those constructed collisions but does not solve refusal of unfamiliar inputs. Fixed distance ranges overlap, and frozen methods fail a separately registered nuisance-grid readiness test. These findings constrain the project pipelines, without assigning any manuscript sound or meaning.

## Source grounding and prior work within the project

E033/E034localized predetermined terminal examples through documentary image mappings and conservative viewing masks. E045retained competing r/m, l/m and iin/m relationships, source-guided provisional readings and an unmapped case. Those informed image reviews did not certify common-letter identity, meaning or independent paleographic truth. E100showed that the retained BiblIA ALTO String elements contain whole lines with spaces and editorial markup, so element boundaries cannot be silently treated as words.

E134adds a fixed rectangular isolation test on already exposed training/discovery images. E135adds a deliberately provisional source-linked annotation schema with overlapping uncertainty. The geometry validator checks source bytes, coordinate bounds and witness references; annotation placement remains primed-assistant judgment. No witness merger, corpus correction or certified OCR target follows.

Table 1. Source-layout and provisional annotation scope

|Record|Count|
|---|---|
|Fixed native training lines|3|
|Certified isolated lines|0|
|Source-linked annotation lines|3|
|Separate witness records|6|
|Candidate regions|16|
|Overlapping uncertainty regions|13|

## Fixed image representations and refusal policies

We use a histogram-based Otsu threshold. The official implementation documentation describes maximization of separation between the two intensity classes. Our application chooses dark pixels with gray<=threshold, resolves ties at the lowest threshold and treats constant-gray images as degenerate empty support. These are explicitly recorded application policies. The original method is credited through its verified bibliographic record; its complete paper was not read in this synthesis. [Official thresholding documentation](https://scikit-image.org/docs/stable/auto_examples/segmentation/plot_thresholding.html), [Otsu1979 publisher-deposited metadata](https://api.crossref.org/works/10.1109/TSMC.1979.4310076).

Artificial ring, hook, stem and double-hook shapes provide known generator classes. Translation, brightness, texture and stroke width vary under a fixed recipe. Raw grayscale, median-background contrast and tight Otsu support resized to a centered square are compared without selecting a manuscript reader. A shared gate rejects degenerate masks or insufficient foreground support.

Table 2. Known-shape accuracy and blank refusal before a distance cutoff

|Representation|Known correct|Known total|Wrong known|Blank false assignments|Blank total|
|---|---|---|---|---|---|
|raw|258|360|102|3|6|
|contrast|264|360|96|3|6|
|centered-binary|360|360|0|3|6|

Known-class success and refusal answer different questions. Textured blank backgrounds pass the foreground gate and receive known labels. This establishes a concrete project-pipeline failure, without asserting that every image model or binarizer behaves this way.

## Exact normalization collisions and score overlap

Independent-axis tight resizing maps every filled rectangular support to the same filled square. Distinct horizontal bar, wide vertical bar and square controls therefore exactly match the normalized stem reference. A deterministic transform cannot recover distinctions it has erased from its output. This constructed counterexample was exposed in correctness fixtures; it is not a fresh random-sample discovery or novel normalization theorem.

An aspect-preserving transform fits the longest side to the same target extent, rounds the other dimension and centers the result. It removes the exact collisions among these examples and keeps all reused known controls correctly classified. Every constructed unknown still receives a known class before distance refusal.

Table 3. Constructed unknowns and the all-known-retention cutoff

|Representation|Exact unknown collisions|Unknown forced labels|Known retained|Unsupported accepted|Unsupported total|Cutoff|
|---|---|---|---|---|---|---|
|old|3|5|360|3|11|0.1123046875|
|aspect|0|5|360|1|11|0.1123046875|

For a closed acceptance rule distance<=tau to retain every correctly recognized known example, tau must reach the largest known nearest distance. To refuse every uniquely classified unsupported example passing the original gate, tau must remain below its smallest nearest distance. The measured supports overlap for both representations, so no such single cutoff exists on this finite control set. This is a deterministic separation statement; it is not a population error estimate.



## Frozen nuisance transport

Templates, transforms, gate and cutoffs remain frozen for a registered grid with new rotations, shear, blur, ink contrast, texture and background slope. Intentional clean baselines and one constant blank duplicate earlier pixels. Engineering fixture exposure and baseline reuse are documented. No control is deleted and no threshold is refitted.

Table 4. Frozen nuisance-grid transport

|Representation|Correct accepted|Known total|Correct coverage|Wrong accepted|Rejected/tied|Blank rejected|Blank total|
|---|---|---|---|---|---|---|---|
|old|528|864|61.1111%|0|336|4|6|
|aspect|774|864|89.5833%|0|90|6|6|

The requirement was correct acceptance of at least ninety percent of the known controls together with refusal of every blank. Both methods miss the joint endpoint. Aspect preservation is materially better on this artificial grid, but its accepted-known coverage falls below the registered level. Previous unsupported-shape failures remain open even where blank refusal improves.


## Reproduction and limitations

Exact protocols, source hashes, recipes, all scores, failed predictions, unit fixtures and independent numerical verifiers are retained under the experiment manifests. Original image bytes, witness distinctions and uncertainty remain immutable. All native image selection here uses previously exposed training material; the final native test remains computationally closed.

Synthetic generator labels do not establish manuscript glyph segmentation, allograph identity, phonetics or word meaning. Artificial nuisance factors are not a handwriting population sample. The same reviewer has seen the selected manuscript clues, so its candidate geometry is not independent paleography. Adaptive control reuse is separate from the frozen nuisance-grid endpoint. No confidence interval, language posterior, broad copying-family rejection or decipherment claim is made.

The internal diagnostic note is not a publication-ready novelty claim. Histogram thresholding, aspect preservation and rejection requirements have substantial prior methodological history; a full primary-literature review and external assessment would be required before making a contribution claim.

## Next research gate

Audit the already retained known-script image and line-coordinate records for geometric benchmark readiness. Keep transcription/editorial policy uncertainties, whole-line element semantics and rights/source distinctions visible. This can support a qualified source-image benchmark design; it cannot reopen historical final-letter prevalence or supply certified native glyph labels automatically. Further same-grid cutoff tuning is closed.

## Plain-language explanation

We checked three different problems that can make a picture match misleading. First, a crop can contain strokes from another line or a drawing. Second, stretching shapes can make different originals identical. Third, a program can force every unfamiliar or blank picture into one of the shapes it knows.

One method recognized every known artificial example, yet still invented shapes in textured blanks. Keeping proportions helped, but an unfamiliar plus sign could still score closer than some genuine known examples. A single cutoff could not keep all the genuine examples and reject all the false ones. When we froze the methods and tested new distortions, the registered requirements still failed.

These are useful checks for building a reader, rather than a translation. Next we will verify picture-to-transcription links in a known writing system before designing a source-image benchmark. Voynich sound values, language and meanings remain unknown.

## Method reference and source status

Nobuyuki Otsu, A Threshold Selection Method from Gray-Level Histograms, IEEE Transactions on Systems, Man, and Cybernetics, volume9, issue1, pages62–66, January1979; DOI10.1109/TSMC.1979.4310076. Citation fields verified in the preserved Crossref publisher-deposited record. IEEE's web page required a browser verification challenge; it was not bypassed. Official documentation supplies the method description. Full original paper and broader prior art remain unread in this synthesis.
