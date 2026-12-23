_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E004b: equal-count entropy and construction controls

Explanatory edition, 2026-09-19. Original numerical report and results remain unchanged. Internal research report. The registered training diagnostic completed in 30.05 seconds. It supports a robust local statistical distinction in the measured representations, not a decipherment or language identification.

## Plain-language explanation

Imagine learning the rules of a board game by watching the moves, without knowing what the players are trying to accomplish. That is roughly where this project stands: we are studying the manuscript's patterns before claiming to understand its message.

We compared small, equally sized samples of Voynich writing with samples from historical texts. A computer found the next Voynich character easier to guess. This remained true when we changed how doubtful spaces were handled. That tells us the pattern is worth explaining, but it does not tell us which language, code, or writing convention produced it.

We then built a simple imitation that chooses each character using the previous character. It came close on one guessing score, but created too many different apparent words. In samples of 256 groups separated by spaces, about 94% were distinct in the imitation, compared with about 75% in one Voynich transcription. We call these groups **tokens**, because we do not yet know whether the spaces really separate linguistic words.

The useful lesson is that a good explanation must account for several things together: predictable characters, recurring token shapes, and where particular characters appear. Matching one score is too easy. We even made ordinary historical text easier to predict with a completely reversible encoding, showing that low uncertainty does not mean a text lacks meaning.

The comparison has limits: the historical samples are few, some are much later, and their printed character codes do not necessarily correspond to Voynich glyphs. We have not translated anything or identified a language. Next we will test whether remembering two characters, or knowing that a token is about to end, improves predictions on separate manuscript pages.

## Main result

Voynich's lower local character uncertainty persists across all six native witness/spacing views and all six selected historical exports. Every one of the 144 registered historical-minus-Voynich mean contrasts is positive under both reported entropy conventions. These cover two panels and two sample budgets, not 144 independent replications or significance tests.

At 2,048 sampled space-inclusive codepoints, reference-style h2 is 1.829–1.914 bits for the native Voynich views and 3.106–3.235 for the historical exports. Inside tokens, with 512 sampled bigram occurrences, actual paired-context conditional entropy is 1.821–1.873 versus 2.721–2.883. These samples match nominal counts; they do not establish a common glyph alphabet or equal independent information.

| Source/view | Local-window h2 | Within-token paired h2 | Distinct fraction in 256 tokens |
| --- | ---: | ---: | ---: |
| ZL strict | 1.8287 | 1.8208 | 0.7482 |
| ZL split uncertain gaps | 1.8799 | 1.8289 | 0.7395 |
| ZL join uncertain gaps | 1.8892 | 1.8422 | 0.7707 |
| IT, all three policies | 1.9139 | 1.8729 | 0.7585 |
| Casebook norm | 3.2355 | 2.7208 | 0.6154 |
| Casebook diplomatic | 3.2309 | 2.7470 | 0.6157 |
| Wormianus fac | 3.2233 | 2.8828 | 0.7437 |
| Wormianus dip | 3.1699 | 2.7453 | 0.7226 |
| Necrologium fac, supplementary | 3.1889 | 2.8748 | 0.7402 |
| Necrologium dip, supplementary | 3.1062 | 2.7696 | 0.6405 |

These are means across 128 fixed-seed resamples. Ranges in the figures are empirical 2.5–97.5 percentiles conditional on the source pool, not population confidence intervals. IT's three identical policies share the same data and sampling namespace. The historical pairs represent only three works and are also correlated.


## What the fixed generators explain—and miss

The three first-order Markov realizations approach ZL strict on within-token paired-context entropy: 1.852–1.860 versus 1.821. Their distinct-token fractions are 0.938–0.943 versus 0.748, however, and their space-inclusive h2 is 2.381–2.390 versus 1.829. Their collision probabilities are about 0.00055–0.00065 versus 0.00369. They generate substantially less token reuse despite inheriting every token length and locus template from the real training sample.

IID generators have within-token paired entropy 3.441–3.451 and distinct fractions 0.997; the fixed copy-mutate variant gives 2.513–2.529 and 0.915–0.923. None of these fixed implementations reproduces the joint descriptive signature. This is an in-sample construction comparison, not a calibrated model-rejection test, and it does not reject all Markov or copying mechanisms. The Markov model was fitted to within-token transitions, so proximity on that statistic is partly by construction. Forced token stopping does not model token-final character preferences.


Six exact symbol-bijection controls preserved every sampled observable to tolerance. All six verbose-encoding controls decoded exactly. Inserting a reversible marker after every nonspace codepoint lowered window h2 to 2.166–2.455 while doubling each complete token's codepoint length. Several expanded controls approach Voynich on the paired within-token measure (1.79–2.01) while differing on other measures. No plaintext information was lost. This illustrates why low character entropy alone cannot identify nonsemantic production or a historical cipher.

## Why estimator names matter

The local-window panel pools overlapping n-grams within separate 32-codepoint windows. H2-H1 and conditional entropy from the actual bigram-context marginal are close there, with a small window-edge discrepancy.

Inside-token rarefaction is different: H1 samples all token positions, while the bigram-context marginal samples only positions with a successor inside the token. Those populations can differ systematically. Independent sampling of n-gram orders adds sampling variation, but the boundary distinction need not disappear with more data. For ZL strict the two within-token means are 1.5764 and 1.8208; they must not be interchanged.

A hand-calculated example makes this explicit: repeat the token `aab` any number of times, forbidding cross-token pairs. H1=0.918296, H2=1, so H2-H1=0.081704. The only predecessor is `a`, whose next character is equally likely `a` or `b`, giving actual conditional entropy 1 bit. Repeating the token 1,000 times changes neither result. The saved synthetic illustration is `results/E004b/boundary_estimator_example.json`; it is an algebraic post-run explanation, not an additional manuscript finding. E004a's single-document reference reproduction remains valid.

## Coverage and comparability limits

- The character-window panel samples 556/682 strict ZL loci, 1,043/1,216 split ZL, 1,038/1,211 join ZL and 1,355/1,575 IT: shorter loci have no valid 32-codepoint window. Longer loci have more possible starts. Whole-token panels use all eligible loci. Neither panel invents character pairs across a Voynich locus boundary.
- Historical files have lost some original document boundaries. No new joins are added, but upstream joins cannot all be excluded. Token empty fields are explicitly discarded; punctuation, private-use signs, combining characters and residual calendar markup otherwise remain as exported.
- The smaller Latin files have only 308/313 nonempty tokens; their 256-token samples cover much of the available pool. Narrow resampling ranges do not imply broad evidence about Latin. Chronology, content, repertoire and cleaning remain imperfectly matched.
- The source audit found one substantive U+A739 difference between each Wormianus Corpora export and its R-cleaned counterpart. It also flagged an apparent Necrologium label/content discrepancy in the study's HTML table. We use exact pinned file labels throughout and have not corrected the source publication or aligned all original glyph expansions. Details: `literature/notes/E004b_control_audit.md` and `data/metadata/E004b_export_differences.json`.
- Sample-size sensitivity is material. ZL strict window h2 rises from 1.716 at 512 codepoints to 1.829 at 2,048; Casebook_norm rises from 2.860 to 3.235. Matching counts helps but does not eliminate distribution-dependent estimator bias.

The prior [Lindemann–Bowern study](https://arxiv.org/abs/2010.14697) already reports low Voynich character entropy. This is a local reproduction and measurement/control extension, with no demonstrated novelty. Nothing here establishes language, meaning, glyph values or a translation.

## Reproducibility and decision

Frozen protocol: `experiments/E004b_matched_controls_protocol_v1.md`. Results: `results/E004b/v1/results.json`; 17,280 per-replicate rows and 144 descriptive mean contrasts are preserved. `compact_summary.csv` includes all 27 native, historical, expanded and synthetic views. Prior E002/E003/E004a bytes and hashes remain unchanged. All 33 correctness tests and saved-aggregate/source checks passed. No validation/test analysis, GPU, packages, Azure resources or background jobs were used.

Reproduce in a fresh output directory with `python tools/run_matched_controls.py --output results/E004b/reproduction`. Source acquisition: `tools/fetch_historical_controls.py`; validation: `tools/verify_matched_controls.py`. Plotting is a separate derivative step with its own manifest.

Next: investigate token-final constraints and higher-order structure while measuring token reuse jointly. Develop and compare a small fixed set of position-aware/higher-order models with folio-separated cross-validation inside the existing training partition. Keep the main validation/test sets sealed until a genuinely predictive model comparison is frozen. A paper would need stronger source/representation audits, broader relevant controls, predictive evidence and a novelty review; the current artifact remains an internal technical report.
