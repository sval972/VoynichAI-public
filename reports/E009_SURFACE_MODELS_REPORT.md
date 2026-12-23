_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E009: a fair prediction test of grouped units

Internal research report, 2026-09-19. Prospectively bounded development experiment; main holdouts remain unused.

## Plain-language explanation

We tested whether predicting documented groups of signs works better than predicting typed characters. To make the comparison fair, every model had to predict the same original token and was given only its original EVA length. The unit models were not told how many grouped signs the token contained.

This required some bookkeeping. A typed token can be produced by several unit sequences. We added the probabilities of all those possibilities, then adjusted for the required token length. Exhaustive tests on tiny artificial alphabets confirm that the resulting probabilities add up to one.

**The new unit models did not outperform our strongest character model.** The better unit model uses the preceding unit and its position. It comes close but predicts worse in every view, and its invented text contains too many unfamiliar forms. In the strict ZL sample, about 43% of its generated tokens are absent from the material it learned from, compared with about 27% in the actual evaluation passages.

This is useful negative evidence. The conversion from E008 remains a valid way to examine the text, but grouping signs does not automatically improve a model. We should retain the stronger character baseline and test a different missing feature: how neighboring tokens connect. None of these results tells us what the manuscript says or establishes its historical alphabet.

## Fixed design and shared target

The [frozen protocol](../experiments/E009_surface_protocol_v1.md) registered two candidates: SU (independent detailed STA units) and S1P (preceding unit plus a finite position bin). Both use E008's 45/55 source-specific lowercase unit inventories. Fixed add-0.5 unigram smoothing and strength-20 contextual backoff were specified before outcomes. No parameter, segmentation or mixture-weight search occurred.

S1P's position is measured in consumed original EVA codepoints, with the same start flag and capped remaining-character count as the earlier character model. Its fitting counts come from canonical encodings on fitting folios only. This is a fixed fitting procedure, not maximum-likelihood optimization of the summed observable-string probability. The baseline is the preserved E006 two-character-plus-position model M2P.

All six unchanged E003 views use the five E005 development folds inside main train. Entire physical folios are held apart during each fit/evaluation split. Every model receives the same externally supplied EVA token lengths. Boundaries, stopping and meaningful text are not predicted.

## Probability audit

For each decoded length n, a finite dynamic program computes the probability of a sequence of units reaching exactly n codepoints without overshooting. The numerator sums the probabilities of **every** unit sequence decoding to the observed token. Their ratio is the token's normalized surface probability. Generation uses the corresponding conditional transitions, so generated tokens have exactly the supplied EVA lengths.

A small illustrative example shows why the sum matters. Suppose units `a`, `b` and `ab` have probabilities 1/4, 1/4 and 1/2. At length two, the total probability of an exact-length hit is 3/4. The token `ab` has probability `(1/2 + 1/16)/(3/4) = 3/4`, because both its composite and its two singleton units can produce it. Scoring only the composite would discard real model probability. This example is algebra, not manuscript evidence.

The test suite enumerates all binary surface strings and compatible unit sequences through length six. It checks normalization, numerator/denominator equality, multiple representations, singleton reduction, supplied-offset fitting, unseen-unit smoothing and conditional generation. An independent verifier uses forward length summation and recursive string probabilities, rather than the fitting implementation's backward-length/forward-string calculation.

For actual observed ZL strict tokens, 3,924 of 5,682 have multiple unit preimages. The mean canonical contribution is 97.33% of SU's preimage mass and 99.91% of S1P's; the remaining contribution was retained. These are model-relative quantities, not probabilities of a historically correct segmentation. Across views S1P's mean canonical share is 99.83–99.93%. All latent generation paths, including noncanonical paths, are saved and replayed.

## Predictive result

Primary values below are equal-folio means of negative log2 token probability divided by original EVA codepoints. Lower is better; all columns now share the same probability target and denominator.

| View | M2P character baseline | SU independent units | S1P contextual units |
| --- | ---: | ---: | ---: |
| ZL|strict-v1 | 1.8478 | 3.0766 | 1.8726 |
| ZL|uncertain-split-v1 | 1.8541 | 3.0660 | 1.8812 |
| ZL|uncertain-join-v1 | 1.8760 | 3.0733 | 1.9086 |
| IT|strict-v1 | 1.8801 | 3.0945 | 1.9184 |

IT's other two policies match exactly and are retained in the outputs. Under both folio and codepoint weighting the ranking is M2P, S1P, SU. S1P is worse than M2P by **0.0248–0.0383 bits per original codepoint** under equal-folio weighting. All registered contrasts, including S1P's large gain over SU, are preserved.

| View | M2P minus S1P loss | Fixed-score folio resampling range |
| --- | ---: | ---: |
| ZL|strict-v1 | -0.0248 | [-0.0377, -0.0111] |
| ZL|uncertain-split-v1 | -0.0271 | [-0.0370, -0.0173] |
| ZL|uncertain-join-v1 | -0.0327 | [-0.0428, -0.0216] |
| IT|strict-v1 | -0.0383 | [-0.0468, -0.0294] |

Negative improvements favor the character baseline. Each range comes from 2,000 resamples of fixed folio scores. None crosses zero, but these ranges omit refitting uncertainty and are **not population confidence intervals**. This adaptive development result does not replace main-holdout confirmation.


S1P also has fewer nominal parameters. In ZL strict its bound across folds is 4,928–5,500, versus M2P's 10,416–11,304; SU has 44. In IT, S1P has 8,154–8,478 versus M2P's 13,416–14,184. These include backoff tables and are bounds, not effective degrees of freedom. Unequal capacity, context definitions, fixed smoothing and externally designed mapping knowledge prevent interpreting the ranking as proof that characters are historically more correct than units. We report the tradeoff without adding post-outcome configurations.

## Decoded generation checks

Both unit models generated excluded-folio token and line templates at three fixed seeds. All strings were decoded to EVA before the unchanged diversity/entropy diagnostics and fitted-vocabulary novelty checks. There are 36 new pools and 5,760 retained metric rows. M2P generation uses the earlier E006 seeds and results; seed ranges are descriptive, not paired experiments or confidence intervals.

In ZL strict:

| Material/model | Distinct-token fraction at 256 draws | Unfamiliar-token fraction |
| --- | ---: | ---: |
| Observed evaluation passages | 0.7461 | 0.2680 |
| Preserved M2P generation | 0.7917–0.8037 | 0.3684–0.3761 |
| SU | 0.9902–0.9926 | 0.9627–0.9655 |
| S1P | 0.8206–0.8262 | 0.4282–0.4382 |

S1P improves strongly on independent units but still overproduces distinct and unfamiliar forms in every view. It also misses these diagnostics more than M2P in this fixed round. All entropy/window panels, sample budgets and negative outcomes are retained; no candidate matches the full diagnostic profile.


## Decision and remaining questions

The bounded round is complete. Keep M2P as the stronger current character baseline and preserve the normalized unit model as a reproducible comparator. Do not immediately enlarge its history or retune smoothing after seeing this failure. E008's measurement sensitivity and E009's predictive ranking answer different questions and are compatible.

The [E010 draft](../experiments/E010_design_brief.md) asks whether existing generators miss dependencies across token boundaries. That tests a different feature of the manuscript using already saved outputs. It does not infer a writer/section cause under E007's failed support gate. The primary units paper reviewed in E008 already discusses edge coupling; generic detection would be replication, not a novelty claim.

Independent image adjudication, historical model comparisons, external source rights, stronger layout evidence and a complete novelty review remain open. The current models assume supplied boundaries and lengths; their fit can reflect transcription, production constraints or several historical mechanisms. No decipherment, language identification or historical unit inventory is established.

## Verification and artifacts

All **72 scientific tests** pass. Every fitting count is reconstructed from fitting folios, every surface numerator/normalizer/canonical mass is independently checked, and every generated token and latent path is replayed. The verifier checks **209,148 prediction rows, 418,296 generated tokens and all 5,760 metric rows**, plus capacity, aggregate scores and resampling sequences. These are repeated computational checks across correlated views, not independent evidence counts. E006 M2P scores reproduce, IT views match, and all earlier frozen hashes remain intact.

The numerical run took **86.28 seconds** on CPU; its core outputs occupy about 16.5 MB before figures. No GPU, Azure, new package or main-holdout analysis. All artifacts remain in VoynichAI.

- Results and provenance, [independent verification](../results/E009/v1/validation.json), test log
- ZL strict detailed results, paired folio differences
- Saved fitting counts, all token probabilities, generated words and latent paths

`python tools/run_surface_models.py --output results/E009/reproduction` creates a new run and refuses overwrites. `python tools/verify_surface_models.py` verifies canonical v1, retaining original validation files on repeats; it takes several minutes because it replays every probability and generation. `python tools/plot_surface_models.py` regenerates the figures. All saved views include the complete fitting, prediction and generation artifacts.
