_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# VoynichAI foundation report

Technical report v0.1 · 2026-09-19 · Internal research record

The foundation is ready for ongoing research. We have an auditable corpus, an evidence map, explicit competing hypotheses, a tested experiment pipeline, and a prioritized next step. The first pilot reproduces a positional regularity under a narrowly defined null. It does not identify a language, historical mechanism, or translation.

## Corpus and reproducibility

Five original transcriptions preserve their native alphabets and disagreements: ZL (5,385 loci), IT (5,215), Currier/D'Imperio (2,196), FSG (4,060), and Claston/v101 (5,367). These are **22,223 readings of overlapping manuscript material**, not 22,223 independent text passages. Published source counts match the parser inventory. IT is the older Takahashi reading preserved in the interlinear tradition, not a claim to be the current original TT. Source provenance and CC0 terms are documented in the [corpus source notes](../literature/notes/corpus_sources.md), based on the [maintainer's source table](https://voynich.nu/transcr.html) and [rights statement](https://voynich.nu/roadmap.html).

Original files, SHA-256 hashes, timestamps, annotations, alternative readings, uncertain spaces, locators and metadata are retained. Derived records are available as JSONL and SQLite. Yale's [IIIF manifest](https://collections.library.yale.edu/manifests/2002046) supplies 213 canvases, including non-text views and foldouts; a verified image-to-folio/locus crosswalk remains future work.

A frozen group split keeps all witnesses and sides/panels of a folio together. The actual allocation is 47 training, 28 validation, and 26 test groups. Folios 1/2 were inspected for parser examples and explicitly assigned to train; the Rosettes structure is conservatively grouped with folios 85/86. Statistical outputs below use training data only. Metadata-level ingestion QA does not turn this into an independent historically unseen corpus.

The core pipeline uses Python's standard library. Fourteen scientific correctness tests cover annotation parsing, wrapped records, metadata resets, invalid loci, fragment boundaries, foldout groups, exact toy permutation equivalence, entropy invariance, and null controls. The main pilot took 44.78 seconds on local CPU. No GPU training or Azure resources were used.

## Research map and strategy

The [15-source evidence map](../literature/notes/research_map.md) separates material history, paleography, linguistic structure, generation models, encodings, and disputed solutions. Full-text and abstract-only access are identified in the structured registry. It is an initial map, not a systematic review completed in one session.

A central design constraint is that both language-preserving transformations and nonsemantic generators can reproduce selected surface properties. The program therefore compares **joint predictions that were not used to tune a mechanism**, with explicit complexity budgets, source-text controls, and held-out evaluation. Entropy, a Zipf-like curve, or a plausible-looking translation alone will not select a solution. The roadmap and [architecture](../ARCHITECTURE.md) make this operational.

Eight registered hypotheses retain simple substitution, more complex encoding, shorthand, nonsemantic generation, local order constraints, layout effects, measurement effects, and mixed production processes. Only a narrow within-line exchangeability claim is contradicted by the present experiment. No broad language or cipher family has been rejected.

## E002: line-position pilot

For each eligible locus, subtract the mean interior-token length from the first and last token lengths, then average the differences across loci. Length is measured in **EVA codepoints**, not established glyphs or phonemes. The prospective [local protocol](../experiments/E002_line_position_protocol.md) restricts analysis to complete basic-EVA P0/P1 loci with at least three tokens, excluding uncertainty, drawing intrusions and linked fragments.

The null independently shuffles token positions within each line while preserving that line's token inventory. We used 9,999 draws, two-sided plus-one p-values, Holm adjustment for the two primary ZL endpoints, and 2,000 folio-group bootstrap resamples for descriptive intervals.

| Sample | Loci / folio groups | First minus interior | Last minus interior |
| --- | ---: | ---: | ---: |
| ZL primary | 682 / 43 | +0.4198 [0.3061, 0.5356] | -0.3910 [-0.5897, -0.1831] |
| IT sensitivity | 1,575 / 45 | +0.4373 [0.3323, 0.5595] | -0.4592 [-0.6215, -0.2952] |

Brackets are 95% folio-bootstrap intervals. Each ZL endpoint has raw p=.0001 and Holm p=.0002. The raw value is the Monte Carlo resolution floor, not an exact tail probability or zero. IT is a correlated measurement sensitivity; its machine-output p-values are exploratory. On 679 loci eligible in both witnesses, the first/last effects are +0.4216/-0.3943 for ZL and +0.3437/-0.4265 for IT.


The within-line exchangeability model does not fit these selected training loci. This reproduces a known structural theme; it is not a novelty or decipherment claim. A shuffled-corpus implementation control gave raw p=.590 and .882, and constant-length/exact-distribution/relabeling checks passed. A single negative control is not a repeated calibration study.

Additional descriptive fingerprints are saved: 5,682 retained ZL tokens and 14,251 IT tokens; within-token conditional EVA entropy 1.9809 and 2.0495 bits. These estimates use unequal selected samples and a specific no-boundary-crossing definition. They are not yet directly comparable with published numbers or evidence against a language family.

## What the result does not settle

The filter retains 682 of 2,817 training ZL loci and 1,575 of 2,647 IT loci. These denominators include nonprose as well as uncertain text; missingness is nonrandom. Shared-locus comparisons help but do not repair every measurement issue.

The final-token contrast changes sign in the paragraph-end-marker strata: for ZL it is -0.6365 when no end marker is present and +0.4165 when one is present. IT shows the same direction change. This is an exploratory observation motivating a paragraph/layout analysis, not a verified interaction or new discovery. A missing marker is not proof that a line is nonfinal. Hand, section, Currier class and token count are also intertwined.

No physical glyph segmentation, complete line-boundary image audit, matched historical-language control, source-language identification or frozen decoder has been produced. The literature review still needs primary historical documents, full paleographic/material studies, non-English coverage, and a broader audit of claimed solutions. These are ongoing research tasks, not reasons to retain Ultra for every coding or analysis step.

## Next phase and paper threshold

1. Run [E003](../experiments/E003_representation_protocol.md): strict versus uncertain-space split/join policies on training data, separating shared-locus reading effects from coverage effects.
2. Verify a small image/folio crosswalk and audit training disagreements with source images and crop coordinates.
3. Design E004: reproduce an exact published entropy setup with matched historical/abbreviated text, reversible cipher, and synthetic controls.
4. Compare frozen mechanisms on several untuned predictions, audit confounds, and only then use reserved validation/test material under a recorded protocol.

A future paper needs a defensible new result, robustness across reasonable readings/units, relevant controls, independent replication and novelty review. A negative result or measurement correction could qualify. This report is the reproducible starting point, not that paper.


