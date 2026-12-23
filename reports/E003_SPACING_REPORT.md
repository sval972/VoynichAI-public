_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E003 spacing sensitivity and image pilot

2026-09-19. Training-only exploratory measurement study. No decipherment or novelty claim.

The apparent shortening of line-ending tokens depends materially on how uncertain spaces are treated. The beginning-token contrast remains positive in the tested aggregate views. These observations narrow the earlier E002 result rather than invalidate its calculation.

## Matched-locus results

A contrast is the endpoint token's EVA-codepoint length minus the mean interior-token length, averaged equally over loci. Split and join are compared on exactly the same loci; neither policy is asserted to recover true words.

| ZL matched set | Loci | First, split | First, join | Last, split | Last, join |
| --- | ---: | ---: | ---: | ---: | ---: |
| Eligible for split and join | 1,211 | +0.5044 | +0.5200 | -0.3725 | -0.1349 |
| Same set, uncertain gaps present | 529 | +0.6135 | +0.6491 | -0.3487 | +0.1954 |

On all 1,211 matched loci the paired split-minus-join difference is -0.0155 for the beginning (95% folio-bootstrap interval [-0.1126, +0.0688]) and -0.2377 for the ending ([-0.3347, -0.1290]). On the 529 affected loci, the ending difference is -0.5440 ([-0.7695, -0.3061]); its aggregate sign reverses between policies. These intervals describe cluster-resampling stability, not causality, population representativeness, or a new confirmatory test. No p-values were computed.

Strict eligibility and both strict effects reproduce E002 exactly. ZL has 682 strict, 1,216 split-eligible and 1,211 join-eligible loci. The five split-only loci cannot enter a paired comparison. IT retains 1,575 loci in every policy because its eligible records lack the relevant uncertain-gap annotations; this is a difference in annotation practice, not independent evidence that the gaps are certain.

The all-three-policy intersection must exclude every uncertain gap. Its zero policy difference is a transformation control, not an empirical robustness finding. This logical issue was corrected prospectively in protocol v0.2; v0.1 remains preserved. Cross-witness paired estimates and paragraph-marker strata are retained in the machine output, with correlated-witness and unknown-paragraph-role limitations.


## Image pilot

Three Yale source JPEGs were acquired: f106r, f106v and f78v, totaling 6,957,932 bytes. All are in the frozen training split. Exact manifest labels, URLs, hashes and dimensions are saved separately from visual review. Five source-pixel regions cover six candidates from the discrepancy-enriched queue, including one exact-text-agreement control. This is a small unblinded inspection, not independent paleographic adjudication or a sample for estimating error rates.

f106r has a visible 106 numeral; the other page mappings rely on manifest labels and layout correspondence. Row alignments are provisional. A narrow terminal gap at f106r.19 and compact groups at f106v.13/.22 illustrate why an automatic boundary rule would be premature. f78v includes variable spacing and crowded writing even where witnesses agree. All six boundary judgments remain unresolved; no corpus reading or analysis exclusion was changed.

See `results/E003/v1/image_review.json` for observations and `data/metadata/image_audit_regions.json` for exact original-image coordinates. Images are attributed to *Cipher manuscript (Voynich manuscript), Beinecke MS 408, Yale University Library*. They are locally cached and are not labeled CC0. Original image sources: [f106r](https://collections.library.yale.edu/iiif/2/1006260/full/full/0/default.jpg), [f106v](https://collections.library.yale.edu/iiif/2/1006261/full/full/0/default.jpg), [f78v](https://collections.library.yale.edu/iiif/2/1006215/full/full/0/default.jpg).

## Consequences

H007 now has direct matched-locus evidence of sensitivity to spacing policy. H005 remains locally contradicted for its original strict sample and statistic; its ending-pattern interpretation must not be generalized across segmentation policies. H006 remains an unresolved layout explanation. No broad language, cipher or nonsemantic-generation family is rejected.

Next: establish historical-control metric reproducibility (E004a), then a prospective matched-size and boundary comparison (E004b). Before stronger positional claims, expand independent image review and register a paragraph/layout analysis. Avoid selecting a representation because it maximizes an effect or resembles a favored language.

## Reproduction and preservation

Protocol: `experiments/E003_representation_protocol_v0.2.md`. Run `python tools/run_spacing.py --output results/E003/reproduction` with a new empty directory; existing runs are protected from replacement. Main numeric runtime: 1.87 seconds. Code, protocol, data and exports are checksum-linked in `results/E003/v1/results.json`; paired deltas and exclusions are available per locus. The image pilot is a subsequent descriptive stage with its own protocol and provenance. E002 source/code/protocol/results remain unchanged. No validation/test text statistics, GPU, Azure resource or long-running job was used.
