_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E005: predicting characters on separate folios

Internal research report, 2026-09-19. Registered development experiment completed; all checks pass. This is progress in modeling transcription structure, not a decipherment or an established new discovery.

## Plain-language explanation

We asked what helps a computer guess the manuscript's next character: remembering more of the preceding characters, or knowing where it is inside a group separated by spaces. We call these groups **tokens**, because we do not know whether they correspond to words in a language.

We divided the available research pages into five groups. The computer learned from four groups and made predictions on the fifth, repeating this until every group had its turn. The two sides of the same physical leaf stayed together. This makes the exercise harder than letting the computer study the very page on which it is tested. Our separate, reserved validation and test pages remain unanalyzed.

**The strongest of the five guessing systems used the previous character plus position within the token.** In the strict version of one transcription, its prediction penalty fell from about 2.39 to 1.94—roughly a 19% reduction compared with remembering only the previous character. Remembering two preceding characters helped less, reaching about 2.20. These numbers measure how strongly the system is penalized for unlikely guesses; lower is better. A 19% penalty reduction does not mean 19% more characters translated or correctly identified.

There is an important catch: we supplied the lengths of the real tokens. The system therefore knew when a token was about to end. We have learned that this information helps predict the written pattern; we have not taught a system to discover the spaces, choose lengths, or read freely from an image.

We also asked each system to make imitation text. Adding position information made the imitation reuse tokens more like the manuscript, but a gap remained. In samples of 256 tokens, about 75% were distinct in the strict transcription, compared with 82–84% in the best character model. About 48% of that model's generated tokens were absent from the pages it had learned from, compared with about 27% of the manuscript tokens on the excluded pages. So it still invents too many unfamiliar forms.

Simply copying whole tokens from the learning pages got close to the manuscript's amount of repetition, but almost never produced an unfamiliar token. Neither extreme explains the full pattern. The next experiment should test a small, fixed combination of character rules and whole-token reuse, alongside a model that combines longer character memory with position. Better imitation still would not prove whether the text is language, a cipher, shorthand, or something else.

## Research question and frozen design

The [prospective protocol](../experiments/E005_prediction_protocol_v1.md) was saved before outcome inspection. It follows the preserved [E005 design brief](../experiments/E005_design_brief.md) and E004b's finding that a first-order construction could approximate one uncertainty measure while missing token reuse.

All six ZL/IT strict/split/join views use the same E003 exclusions. Counts and vocabularies are fitted separately for every view and development fold. The fold manifest deterministically assigns the 47 main-training folio groups to five folds. Hash assignments and unequal support were accepted before fitting. ZL strict has 43 eligible groups; the other views have 45. IT's three policy views have identical eligible data, so tables and figures display them once. They are not three replications.

| View | Eligible loci | Tokens | Encoding characters | Eligible folios by fold 0–4 |
| --- | ---: | ---: | ---: | --- |
| ZL strict | 682 | 5,682 | 29,673 | 14, 8, 9, 6, 6 |
| ZL split doubtful gaps | 1,216 | 11,044 | 55,277 | 15, 8, 10, 6, 6 |
| ZL join doubtful gaps | 1,211 | 10,237 | 55,199 | 15, 8, 10, 6, 6 |
| IT, all three policies | 1,575 | 14,251 | 72,532 | 15, 8, 10, 6, 6 |

Every scored model defines a normalized probability distribution on strings of an externally supplied length. The fixed alphabet is 25 basic-EVA codepoints, not an inferred set of historical glyphs. Token starts reset context; no character transition crosses a token. Unigram smoothing is 0.5 per symbol; other contexts use 20 backoff pseudo-observations. There was no tuning.

| Model | Information used for the next character |
| --- | --- |
| U | Overall character frequency |
| P | First-position flag and whether zero, one, or at least two characters remain |
| M1 | Previous character, or a special token-start context |
| M2 | Previous two characters, padded at token start |
| M1P | M1 plus the P position bin |

M2 and M1P back off to M1, and M1/P to U. All allowed characters retain positive probability. The primary score averages bits per character equally over physical folios. The secondary score pools character losses. Every character probability and token loss is saved. This is five-fold development cross-validation inside previously explored training material; it is not a fresh main-holdout confirmation.

## Predictive results

Lower is better. **Equal-folio weighting, the registered primary endpoint:**

| View | U | P | M1 | M2 | M1P |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL strict | 3.8607 | 3.0883 | 2.3918 | 2.1952 | 1.9419 |
| ZL split doubtful gaps | 3.8610 | 3.0989 | 2.3974 | 2.2004 | 1.9459 |
| ZL join doubtful gaps | 3.8610 | 3.1333 | 2.3937 | 2.1955 | 1.9734 |
| IT, all three policies | 3.8677 | 3.1066 | 2.4267 | 2.2197 | 1.9823 |

**Character-weighted sensitivity:**

| View | U | P | M1 | M2 | M1P |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL strict | 3.8600 | 3.0033 | 2.2362 | 2.0439 | 1.8001 |
| ZL split doubtful gaps | 3.8672 | 3.0242 | 2.2603 | 2.0669 | 1.8149 |
| ZL join doubtful gaps | 3.8672 | 3.0650 | 2.2502 | 2.0553 | 1.8395 |
| IT, all three policies | 3.8682 | 3.0301 | 2.2995 | 2.0976 | 1.8555 |

The model ordering is identical under both weightings and every view: M1P, M2, M1, P, U. Supplying positional information to M1 improves the primary score by 0.4203–0.4514 bits/character; adding a second preceding character improves it by 0.1966–0.2070. The largest contrasts are not selected for inference: all five registered comparisons are reported below.


M1P's advantage over M2 is 0.2221–0.2545 bits/character across views. This does not compare equal effective capacities or establish a causal role of real word endings. However, the simple observed context-count diagnostic is smaller for M1P: in ZL strict, 75–80 rows including backoff versus 190–202 for M2; nominal parameter bounds are 1,800–1,920 versus 4,560–4,848. All fold-level support, count cells and capacity diagnostics are in the saved `fold_scores.csv` files.

The ranking survives the tested spacing policies. These use different eligible locus sets, so between-policy score differences are not a matched-locus estimate of the effect of changing spaces. The within-view model comparisons do score exactly the same tokens. IT is a related transcription of the same manuscript, not an independent corpus.

## Generation: remaining mismatch in token reuse

Each fitted model generated the exact token-length templates of its excluded folios, using three frozen seeds. LEX samples fitting token occurrences of the required length; it is a construction reference, not a scored predictor. Its zero probabilities for most unfamiliar tokens make it unsuitable for the current likelihood comparison.

The following table gives ZL strict results. A range is the minimum–maximum of the **three realization means**, each based on 32 metric resamples. It is not a confidence interval. Novelty is the complete-pool fraction absent from the corresponding fold's fitting vocabulary, including repeated occurrences.

| Construction | Space-inclusive window h2 | Within-token paired h2 | Distinct fraction, 256 tokens | Collision probability | Novelty vs fitting vocabulary |
| --- | ---: | ---: | ---: | ---: | ---: |
| Observed | 1.8371 | 1.8278 | 0.7461 | 0.00387 | 0.2680 |
| U | 3.6919–3.6986 | 3.4375–3.4475 | 0.9972–0.9983 | 0.00001–0.00002 | 0.9868–0.9882 |
| P | 3.0189–3.0227 | 3.2444–3.2606 | 0.9744–0.9766 | 0.00026–0.00028 | 0.9442–0.9504 |
| M1 | 2.4395–2.4680 | 1.9052–1.9541 | 0.9368–0.9482 | 0.00050–0.00067 | 0.8272–0.8342 |
| M2 | 2.3828–2.3940 | 1.8338–1.8497 | 0.8945–0.9060 | 0.00109–0.00123 | 0.7545–0.7626 |
| M1P | 2.0455–2.0830 | 1.8348–1.8569 | 0.8235–0.8354 | 0.00206–0.00229 | 0.4761–0.4859 |
| LEX | 1.9369–1.9443 | 1.8132–1.8311 | 0.7350–0.7363 | 0.00375–0.00399 | 0.0000–0.0000 |

M1P brings distinct-token fractions and collisions closer to observed values than M1 or M2, while retaining too much novelty and too little repetition. That pattern appears in every tested view. LEX approaches the observed distinct-token fraction but undershoots novelty: observed fractions are 0.2068–0.2680 across views; LEX is zero except for one absent-length fallback per seed in ZL join (1/10,237 tokens). No evaluation token enters the fitting lexicon.


The figure includes all constructions and all seeds across the four distinct data views. Saved machine-readable results also include every smaller-budget result, length summary, collision measure and empirical resampling range: 114 pools × 32 replicates × five panels = 18,240 rows. Every generation preserves observed token lengths exactly. Small sample length differences between constructions arise from drawing different token occurrences, not from changed full-pool length distributions.

Window h2 is H2−H1 on sampled local windows including spaces. Within-token paired h2 uses the actual preceding-character marginal from the sampled bigrams; the separately saved within-token H2−H1 has a different denominator/marginal convention. They must not be conflated. These generation diagnostics are not predictive log losses. The observed diagnostic means differ slightly from E004b because this protocol specified 32 resamples instead of 128; E004b has not been rerun or overwritten.

## All registered paired comparisons

Each entry is mean improvement in bits per character [2.5%, 97.5% fixed-score folio resampling range]. Positive means the second model predicts better. Ranges use 2,000 whole-folio draws without refitting; training uncertainty, shared fitting sets, model-selection uncertainty and population sampling are not fully modeled. No p-values or formal family rejections are claimed.

| View | U→P | U→M1 | M1→M2 | M1→M1P | M2→M1P |
| --- | --- | --- | --- | --- | --- |
| ZL strict | 0.7723 [0.7262, 0.8149] | 1.4689 [1.4022, 1.5375] | 0.1966 [0.1794, 0.2124] | 0.4499 [0.4260, 0.4741] | 0.2533 [0.2223, 0.2890] |
| ZL split doubtful gaps | 0.7622 [0.7205, 0.8018] | 1.4636 [1.4034, 1.5237] | 0.1969 [0.1828, 0.2112] | 0.4514 [0.4313, 0.4702] | 0.2545 [0.2292, 0.2763] |
| ZL join doubtful gaps | 0.7277 [0.6829, 0.7693] | 1.4673 [1.4045, 1.5256] | 0.1982 [0.1839, 0.2126] | 0.4203 [0.4013, 0.4387] | 0.2221 [0.1991, 0.2442] |
| IT, all three policies | 0.7611 [0.7249, 0.7982] | 1.4410 [1.3800, 1.4988] | 0.2070 [0.1912, 0.2224] | 0.4445 [0.4266, 0.4618] | 0.2374 [0.2149, 0.2579] |

## Interpretation and limits

**Observation:** finite character-history and position rules transfer across excluded folios in this development partition. The strongest registered character model still misses the joint reuse/novelty signature. **Inference:** future baselines should account for both boundary-relative constraints and recurring token forms. **Unresolved hypothesis:** a limited combination of local character rules and lexical recurrence might explain more of the structure. Such a combination could be compatible with many historical mechanisms.

The positional bin includes beginning and distance-to-end information; this study does not isolate their contributions. All models condition on supplied lengths; none predicts natural stopping, segmentation, token order, paragraph roles or image glyphs. Consequently E005 does not confirm H006's paragraph/layout explanation. Main holdouts remain unexamined for statistical outcomes. Exclusions are selective, folds unequal, and writing hand, section and Currier annotations are not controlled here.

There is no analogous new historical-control prediction experiment in E005. We cannot claim this model ranking is unique to Voynich. Existing entropy comparisons do not supply that missing benchmark. Original manuscript units and reliable boundary readings remain unresolved. A predictive or generative fit establishes neither semantics nor absence of semantics, nor a cipher family, author, date or language. Publication would require a primary-literature novelty audit and stronger controls; this document is an internal research report.

## Verification and next decision

The [validation record](../results/E005/v1/validation.json) confirms reconstruction of every saved character probability, loss, model count table, aggregate and paired resampling range. Every generated token replays from fitting-only models and fixed seeds. Token lengths, lexical membership, novelty, fallback accounting and train-only fold separation pass. All 18,240 metric rows satisfy exact budgets; all summaries reconstruct and the first resampling replicate replays for every pool. The 41 scientific tests pass, including eight added for normalized probabilities, hand calculations, fixed-length probability sums, token-start isolation, scoring/sampling consistency and evaluation-data isolation. Previous source, protocol, code, numerical-result and report hashes remain intact.

Runtime was 62.02 seconds on the local CPU. Core outputs occupied approximately 21.5 MB before figures. No GPU, Azure, new package or background job is needed. No numerical protocol deviation occurred. The post-run figures and narrative are explanatory artifacts; their hashes are saved separately from the frozen execution record.

Next: design E006 as a bounded development comparison of M1P, a combined two-character-plus-position model, and fixed character/whole-token mixtures. Preserve positive probability for unfamiliar tokens and evaluate reuse and novelty together. Freeze model choices before running; do not optimize repeatedly against these diagnostics. Independently resume sourced glyph/boundary audits, metadata support checks and historical comparability work. The [E006 design brief](../experiments/E006_design_brief.md) records the decision and its limits.

## Artifacts and reproduction

- Execution results and provenance, scientific test log, frozen folds.
- Each view directory contains compressed token predictions, fitted counts and generated loci, plus folio/fold scores, paired differences, complete metric samples and summaries. The root results file maps every view to its directory and checksum.
- [Model implementation](../src/statistics/development_models.py), [runner](../tools/run_development_models.py), [independent verifier](../tools/verify_development_models.py), [figure builder](../tools/plot_development_models.py).
- [E004b explanatory edition](E004B_MATCHED_CONTROLS_REPORT_explained.md) adds a nontechnical introduction while preserving the original report bytes.

Run `python tools/run_development_models.py --output results/E005/reproduction` into a new empty directory. Existing runs cannot be overwritten. The verifier audits the canonical v1 run; plotting reads its frozen results. The figure builder alone requires the already installed matplotlib. All work remains inside VoynichAI.
