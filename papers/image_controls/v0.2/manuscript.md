_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Image and sequence-reading controls for manuscript research

Internal methods note, version 0.2, VoynichAI, 2026-10-02. Unpublished. This additive edition preserves [version 0.1](../v0.1/manuscript.md) and all earlier decoder/boundary papers. Broad novelty, authorship, source rights, independent paleography and publication review remain open.

## Abstract

Recognition scores can improve while a manuscript remains unreadable. Earlier project controls exposed image contamination, destructive normalization and unsupported-class assignment. This edition adds source geometry, exact editorial-export contracts and fixed whole-line learning controls. Supplied polygons overlap, although their coordinate frame is valid. A small correctly paired CTC model narrowly beats mispaired and blank-image controls, yet fails an ordering test and emits far less text than required. Exact path and edit-operation audits expose a concrete mechanism by which scrambling can lower error without useful reading. All claims concern finite development controls; no script, sound or language is identified.

## Earlier visual controls and source limits

The [earlier edition](../v0.1/manuscript.md) documents known artificial-shape success alongside unsupported readings, normalization collisions, finite cutoff overlap and failed nuisance transport. Those controls and primed native-image reviews do not constitute physical glyph truth. Source-backed cropping and exact hashes preserve evidence; independent paleography remains a distinct gate.

The retained known-script sample provides whole-line ALTO String exports. It was chosen because exact source image/XML links were already available, with no inference favoring its language as a Voynich candidate. Editorial marks, line-internal spaces, an unresolved Latin character and ligature conventions are retained. No character boxes or final-form policy are supplied by this analysis.


Exact rational source rectangles and polygons are tested in their declared pixel frame. All source masks use a frozen pixel-center raster policy, independently checked by ray parity. Neighboring support overlaps survive original contour masking. Baselines have source extent mismatches. These annotations can support a qualified line benchmark, but not clean physical ownership of every stroke.

Table 1. Known-script source geometry and qualified export

| Measure | Count |
| --- | --- |
| Source line rectangles | 65 |
| Positive rectangle-overlap pairs | 63 |
| Valid contained polygons | 65 |
| Positive mask-overlap pairs | 63 |
| Pixels with multiple memberships | 55426 |
| Maximum mask coverage | 2 |
| Baselines wholly vertex-contained | 0 |
| Eligible whole-line exports | 42 |
| Excluded whole-line exports | 23 |
| Fit lines | 19 |
| Development lines | 23 |

Eligibility excludes entire lines when they contain editorial delimiters or characters outside the declared export inventory. No internal cleaning or Unicode normalization is performed. The two all-source overlap components are assigned to fit and development before exclusion; their mask supports share no pixels across groups. Both columns and text were previously exposed, and they belong to one page, so these are adaptive development groups.

## Sequence objective, credit and decoding limitation

Graves, Fernandez, Gomez and Schmidhuber introduced CTC in ICML 2006. It sums paths with blanks and repeated-label collapse to assign probabilities to complete unsegmented label sequences, and provides forward/backward training recurrences. Their paper explicitly distinguishes approximate best-path decoding from selecting the most probable complete labelling. [Primary author-hosted paper](https://www.cs.toronto.edu/~graves/icml_2006.pdf), [author publication list](https://www.cs.toronto.edu/~graves/).

Our small log-domain core is checked against exhaustive paths and numerical derivatives. Its backward variable excludes current-frame emission; the primary paper uses an emission-including convention. The independently checked probabilities/gradients, rather than identical variable spelling, establish agreement. The linear image-emission model is a deliberately small project control, without recurrent state or replication of the original paper's empirical model. The CTC method is not a contribution claim.

## Frozen line-learning controls

Original masked gray lines are resized preserving aspect and processed in known-script RTL order, with fixed vertical/context ink features and a linear emission matrix. Correctly paired and cyclically mispaired targets receive identical initial weights, balanced updates and preprocessing. Blank-image evaluation preserves sequence length and bias. Fixed final weights are used without selecting the best development epoch.

Table 2. Fixed final line-learning comparisons

| View | Errors | Target codepoints | Codepoint error | Exact lines |
| --- | --- | --- | --- | --- |
| Paired fit | 274 | 312 | 87.82% | 0 |
| Mispaired fit scored on original targets | 283 | 312 | 90.71% | 0 |
| Paired development | 329 | 359 | 91.64% | 0 |
| Mispaired development | 333 | 359 | 92.76% | 0 |
| Paired blank development | 343 | 359 | 95.54% | 0 |
| Mispaired blank development | 338 | 359 | 94.15% | 0 |

The narrow image-dependence endpoint passes by a small error-count difference. No complete line is correctly read, and the error remains high. A single page and seed cannot establish a population advantage. CER sums edit costs over original codepoint targets, includes spaces and may exceed unity; it is not a percentage of correctly deciphered text.


## Ordering and decoder-path diagnosis

Reversal, rotation and deterministic permutation preserve the exact multiset of feature rows; mean replacement preserves their average. These are controls of emissions, not plausible reconstructions of handwritten pages or tests of Voynich writing direction. Original order fails the frozen comparison against permutation median.

Table 3. Frozen paired development feature ordering

| Feature view | Edit errors |
| --- | --- |
| Original | 329 |
| Reversed rows | 332 |
| Half-cycle rotation | 334 |
| Mean-only rows | 359 |
| Median of fixed permutations | 328.0 |

Let N be the number of nonblank argmax frames and R the number of adjacent equal nonblank frames. Greedy decoded length is exactly N-R. Permuting rows preserves frame-label counts but changes adjacency and collapse. Optimal edit-operation ranges are computed without choosing an arbitrary alignment; their extrema are marginal, not necessarily jointly realizable.

Table 4. Frozen original development path and edit diagnosis

| Measure | Count |
| --- | --- |
| Target codepoints | 359 |
| Decoded codepoints | 47 |
| Nonblank argmax frames | 62 |
| Repeated neighboring nonblank frames | 15 |
| Observed edits | 329 |
| Summed length lower bound | 312 |
| Deletion minimum over optimal edits | 312 |
| Deletion maximum over optimal edits | 312 |
| Insertion minimum over optimal edits | 0 |
| Insertion maximum over optimal edits | 0 |
| Substitution minimum over optimal edits | 17 |
| Substitution maximum over optimal edits | 17 |

The original prediction is severely incomplete. Its length lower bound accounts for most observed cost, and all optimal aggregate edits in this case require deletion plus substitution. Permuting the features increases decoded length by separating repeated guesses; some edit counts fall although order is destroyed. This diagnoses the frozen greedy pipeline, without proving that exact posterior decoding, a richer network or better source data would fail. Best-path approximation and image representation/capacity remain separate unresolved bottlenecks.

## Reproduction and research implications

Frozen protocols, prior-hash checks, source spans, all outputs, scientific fixtures and independent verifiers remain in E141-E147. The final native test groups remain computationally closed. Source mask overlaps, editorial fidelity, atypical allograph policy, mixed-source rights and independent-reader gates remain visible. No new native image/text, source correction, GPU or Azure resource was needed.

A methods paper could eventually describe the evaluation safeguards and diagnostic cases, but this note is not publication-ready. Broader primary prior art, independent assessment and stronger real-image positive controls are needed before a methodological novelty or general recognition claim. No researcher was contacted and nothing published.

## Next research gates

Verify a small probability-summing prefix decoder on exhaustive known answers before evaluating frozen real-image weights. Any resulting comparison is an explicitly exploratory diagnostic, not retroactive rescue of earlier readiness predictions. After that, audit exact paired-source identity for the second retained XML sample before acquiring its image or changing model capacity. New-pixel source transport must preserve exposed-text status and source/manuscript independence limits.

## Plain-language explanation

A small program can improve its score without actually reading. Our practice model produced a few characters, and giving it shuffled input sometimes helped the score simply because repeated guesses were merged less often. It still failed to read any complete line.

We kept every failure and checked the source links and calculations independently. The known-script answers are editorial transcriptions from one already seen page, so even a good future score would need stronger checks on other sources.

The next question is whether the decoder is losing useful probabilities by choosing each image step separately. Then we can make a better decision about more data and a larger model. These are steps toward a trustworthy reader, not a Voynich translation.

## Primary reference and access status

