_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E010: neighboring token edges reveal a missing model dependency

Completed 2026-09-19. Registered training-development diagnostic; all fixed outcomes retained. No decipherment, main-holdout confirmation or novelty claim.

## Plain-language explanation

**Question.** Do our artificial texts miss a relationship between the ending of one token and the beginning of the next? A token is simply a space-delimited piece of the transcription; it is not yet known to be a linguistic word.

**Approach.** For each line, pair every token ending with the next token beginning. Compare the observed pairings with 100 rearrangements that keep that line's endings and beginnings but shuffle their partners. Apply exactly the same check to the artificial texts saved in E006 and E009. These texts already have the same line layout and token lengths as the manuscript sample. Repeat using individual EVA transcription characters and the checked STA groups.

**Finding.** The manuscript has a clear descriptive excess of neighboring-edge association in all six views and both representations. The saved generators sit near the shuffled reference. Even the strongest character model and its whole-token mixture miss this pattern. In the strict ZL sample, the corrected EVA score is about 0.172 bits per boundary; all twelve generated texts fall between -0.00495 and +0.00403. Negative values mean slightly less association than the average shuffled reference, not negative information in the raw text.

**What this means.** Making plausible tokens one at a time is insufficient for this measured property. A useful next predictor should be allowed to remember how the previous token ended, then prove that this helps on folios excluded from fitting. The information score is not a percentage of the manuscript decoded, and it does not by itself establish how much a fitted predictor will improve.

**What it does not mean.** We have not discovered grammar, a language or meanings. Layout, neighboring lengths, transcription and nonsemantic production rules can also create associations. Related edge-coupling research is already published. Our contribution here is a checked failure diagnostic for our existing models, not a new historical claim.

**Next step.** Freeze a small cross-token prediction round with a length/position control, then test it on the existing excluded training folios. Generate text using its own previous output and check both this boundary pattern and the repetition/novelty balance. Keep the main validation and test sets reserved.

## Design and preservation

[Protocol](../experiments/E010_edges_protocol_v1.md), [original draft](../experiments/E010_design_brief.md), root result, [verification](../results/E010/v1/validation.json), [next draft](../experiments/E011_design_brief.md).

Exactly six existing views; observed plus E006 M2P/M2P_LEX (seeds 20261011–13) and E009 SU/S1P (20261021–23). There are 78 pools and 156 pool/representation analyses. Every generated locus matches its original token count, length sequence and development fold. No new model fitting, generation, corpus acquisition, tuning or statistical holdout calculation occurred.

EVA means original transcription codepoints. STA means canonical detailed source-specific units, recomputed from each generated surface string; E009 latent paths are not treated as observed units. IT policies have identical inputs and identical outputs, so the table shows them once. ZL policy views differ in both boundaries and eligible sets; cross-policy differences are not isolated causal spacing effects.

## Fixed numerical outcomes

Raw mutual information I measures association in the pooled pair table. The correction D subtracts the mean I from 100 within-locus right-edge permutations. Unit: bits per boundary. All boundaries are equally weighted; there is no equal-folio endpoint here.

| View | Representation | Boundaries | Raw I | Reference mean | Observed D | All 12 generated D values: range |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| ZL strict | EVA | 5,000 | 0.209049 | 0.037548 | 0.171500 | -0.004946 to +0.004024 |
| ZL strict | STA | 5,000 | 0.236521 | 0.062415 | 0.174105 | -0.007861 to +0.005875 |
| ZL split | EVA | 9,828 | 0.233008 | 0.026586 | 0.206422 | -0.004576 to +0.002441 |
| ZL split | STA | 9,828 | 0.256991 | 0.045112 | 0.211879 | -0.004196 to +0.002454 |
| ZL join | EVA | 9,026 | 0.198502 | 0.026413 | 0.172088 | -0.001210 to +0.001200 |
| ZL join | STA | 9,026 | 0.220353 | 0.043903 | 0.176450 | -0.003383 to +0.002440 |
| IT (all three policies) | EVA | 12,676 | 0.208024 | 0.021669 | 0.186354 | -0.002977 to +0.001844 |
| IT (all three policies) | STA | 12,676 | 0.230324 | 0.037762 | 0.192563 | -0.004879 to +0.001981 |

Every one of the 144 registered observed-minus-generated corrected differences is positive, from 0.167477 to 0.216075 bits per boundary. These are descriptive comparisons of correlated views and saved realizations, not 144 independent tests or a significance claim. No p-values were registered or calculated.


Figure: each dot is one saved generation seed; stars show observed text. Negative corrected values are retained. Different alphabets make the two panels unsuitable for a ranking of linguistic strength. The gap between observed and generated values is the relevant comparison within each panel.

The strict ZL model breakdown retains all seeds in their original order:

| Representation | Generator | Seed 1 D | Seed 2 D | Seed 3 D |
| --- | --- | ---: | ---: | ---: |
| EVA | M2P | -0.001823 | -0.004946 | -0.001002 |
| EVA | M2P_LEX | -0.002622 | -0.004029 | -0.001908 |
| EVA | SU | +0.002369 | +0.004024 | -0.003537 |
| EVA | S1P | +0.000824 | -0.001484 | +0.003862 |
| STA | M2P | -0.005659 | -0.007861 | -0.004324 |
| STA | M2P_LEX | -0.002455 | -0.000902 | -0.001675 |
| STA | SU | +0.003536 | +0.002770 | +0.002897 |
| STA | S1P | +0.000459 | -0.005169 | +0.005875 |

Complete unrounded model/seed results for all six views are in each view's `summary.csv`, `contrasts.csv` and `results.json`. Each `permutation_statistics.csv` retains all 2,600 randomized scores per view; `joint_counts.jsonl.gz` includes original and randomized cell counts, and `locus_edges.jsonl.gz` contains each original pair-column inventory and length template.

## What the reference controls

For every locus, the reference fixes the left-edge column and shuffles the right-edge column among its boundary positions. It preserves each line's left and right inventories, boundary count and line membership, hence the pooled marginals. It does not move boundaries across lines. All current eligible lines have at least two boundaries, so 100% of boundaries are position-permutable; repeated symbols can still leave individual values unchanged.

It breaks immediate partner pairing and can also break associations with boundary position and adjacent-token length. It is a pair-table randomization, not an asserted valid shuffled manuscript. Generated pools keep the observed length templates before randomization, but need not have matching edge frequencies or line-specific content. They can therefore have nonzero corrected values even under separate-token generation.

The per-observed-view Monte Carlo standard error of the reference mean is 0.000164–0.000442 bits. This describes precision of the finite randomization average only. It is not uncertainty about manuscript sampling, refitting, folio variation or historical interpretation. The ranges across three model seeds are also not confidence intervals. The reference correction is not a universally unbiased estimate of true dependence.

## Verification and runtime

Independent replay reconstructs all 203,684 locus-edge records and 15,756 complete joint-count tables (raw plus every randomization). It separately reconstructs eligible training records, source-generation matching, canonical units using interval packing, and index-based shuffles. An entropy-identity calculation independently matches the runner's direct mutual-information formula, including every correction, Monte Carlo SE and model contrast. Exact IT policy invariance and all earlier frozen hashes pass. All 80 scientific tests pass, including eight new boundary/count/unit/permutation tests.

The CPU analysis took 179.16 seconds. Core results plus the scientific figure total about 23.6 MB before the small verification/report files; replay takes additional minutes. No GPU, Azure, package installation or pending background task is required for this saved result. The plot legend was moved after visual inspection to expose one value label; analytical outputs and protocol were unchanged. No numerical protocol deviations or selective reruns occurred.

## Interpretation, prior art and next decision

Observation: all four fixed saved generator families miss this measured edge-coupling signature across both checked representations. Inference: the tested separate-token production rules and supplied templates are insufficient for this diagnostic. Hypothesis for E011: information from a completed preceding token improves conditional first-character prediction beyond a fixed length/position control on excluded training folios. That hypothesis has not yet been tested.

The [E008 primary-source audit](../literature/notes/E008_source_audit.md) documents [Rozanova and Temerev's units preprint](https://arxiv.org/html/2608.17096v1), which already studies token-edge association and shuffled references. E010 is not an exact reproduction of its corpus, mappings, null or headline estimate. We reuse none of its analysis code. Published manuscript-wide information exposure remains disclosed; our own main-holdout computations remain untouched.

The [E011 draft](../experiments/E011_design_brief.md) proposes a bounded predictor change with unchanged within-token M2P behavior. Direct prediction can test incremental utility while generation checks whether the proposed change restores this pattern without worsening already mismatched reuse. Independent image/boundary adjudication, historical mechanism controls and fuller novelty assessment remain unfinished. A paper claim needs more than this internal model diagnostic.
