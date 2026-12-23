_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E006: character memory, copying and unfamiliar tokens

Internal research report, 2026-09-19. Completed the four prospectively specified configurations and all registered diagnostics. The main advance is a better structural baseline, not a decipherment or an established novel discovery.

## Plain-language explanation

The last experiment showed that a character's position inside a group separated by spaces helps us predict it. We call such a group a **token** because we do not yet know whether it is a word. This time we tested two ideas: remember one more character, and sometimes copy an entire token already seen on other pages.

We trained each system on four groups of manuscript leaves and tested it on the fifth, cycling through all five groups. Both sides of a leaf stayed together. The separately reserved validation and test sets remain unanalyzed. These are still development experiments: we chose this round's models after seeing the previous round's results.

**Remembering two preceding characters, while still using token position, helped consistently.** In the strict version of one transcription, the prediction penalty fell from about 1.94 to 1.85 bits per character. Lower means the system assigns better probabilities to the writing on excluded pages. This is roughly a 5% reduction in the penalty, not a percentage of the manuscript translated.

Adding whole-token copying to that stronger system helped much less: the penalty fell from about 1.85 to 1.84. In two of the four distinct data views, our resampling range includes no improvement. That is too weak a basis for saying copying is necessary to explain the pattern, and certainly does not show that the original writer copied half the text. The 50% setting was our deliberately fixed experiment setting.

The imitation text exposes another tradeoff. In the strict transcription, about 27% of tokens on excluded pages were unfamiliar relative to the pages used for learning. The stronger character-only model generated about 37% unfamiliar tokens; its copying mixture generated about 18%. Copying also brought repetition closer to the manuscript, but now produced too few unfamiliar forms. The best prediction score therefore did not give a complete match to the manuscript's patterns.

All systems were supplied with the real token lengths and space locations. They have not learned to discover those boundaries, read images or recover meaning. The next step is to audit whether our data fairly represent different page groups and attributed writing hands, and to revisit uncertain transcription units. We will keep this round's models fixed instead of adjusting the copying percentage until the charts look convincing.

## Design and preservation

The [E006 protocol](../experiments/E006_joint_models_protocol_v1.md) was frozen before its outcomes. It retains the E005 development folds, six ZL/IT source/spacing views, all exclusions, the 25-codepoint EVA alphabet, fixed smoothing and externally supplied token lengths. ZL strict includes 682 loci, 5,682 tokens and 43 folio groups; split/join include 1,216/1,211 loci and 45 groups; IT includes 1,575 loci and 45 groups. IT's three policies are identical and are displayed once, not counted as independent replications.

M1P is the unchanged previous-character-plus-position baseline. M2P adds a second preceding character and backs off to M1P with the same last character and finite position bin. Both use the E005 smoothing settings. Their corresponding LEX mixtures sum **whole-token probabilities**, not character-by-character mixtures:

`q_mix(token | length) = 0.5 × q_char(token | length) + 0.5 × p_fitting_token(token | length)`.

The lexical term samples fitting token occurrences of the required length. If that length is absent, the mixture uses its character model exclusively and flags the fallback. The separate pure-LEX generation reference retains E005's unigram fallback. All counts and lexical inventories exclude the evaluated physical folios. Models receive the same length templates and never learn from another witness's evaluation text. No weight, context or smoothing search was performed.

## Prediction results

Primary endpoint: equal weight per physical folio, bits per character; lower is better. Secondary values weight every character equally.

| View | M1P | M2P | M1P + LEX | M2P + LEX |
| --- | ---: | ---: | ---: | ---: |
| ZL strict | 1.9419 | 1.8478 | 1.8723 | 1.8407 |
| ZL split doubtful gaps | 1.9459 | 1.8541 | 1.8716 | 1.8422 |
| ZL join doubtful gaps | 1.9734 | 1.8760 | 1.9064 | 1.8706 |
| IT, all three policies | 1.9823 | 1.8801 | 1.9062 | 1.8689 |

Character-weighted sensitivity:

| View | M1P | M2P | M1P + LEX | M2P + LEX |
| --- | ---: | ---: | ---: | ---: |
| ZL strict | 1.8001 | 1.7042 | 1.7252 | 1.6928 |
| ZL split doubtful gaps | 1.8149 | 1.7158 | 1.7258 | 1.6951 |
| ZL join doubtful gaps | 1.8395 | 1.7354 | 1.7578 | 1.7213 |
| IT, all three policies | 1.8555 | 1.7491 | 1.7655 | 1.7284 |

M2P improves on M1P by 0.0919–0.1022 bits/character in the primary score. Adding LEX improves M1P by 0.0670–0.0760, but improves M2P by only 0.0054–0.0118. The aggregate ordering is identical across all views and both weightings: M2P+LEX, M2P, M1P+LEX, M1P. M1P's predictive values exactly reproduce E005.


The four fixed paired comparisons follow. Values are mean improvements [2.5%, 97.5% fixed-score folio-resampling range]. Positive means the candidate predicts better. There are 2,000 draws per comparison, without refitting; these ranges are not population confidence intervals and do not include all training or model-selection uncertainty.

| View | M1P→M2P | M1P→M1P+LEX | M2P→M2P+LEX | M1P+LEX→M2P+LEX |
| --- | --- | --- | --- | --- |
| ZL strict | 0.0941 [0.0802, 0.1074] | 0.0696 [0.0537, 0.0850] | 0.0070 [-0.0025, 0.0169] | 0.0315 [0.0216, 0.0422] |
| ZL split doubtful gaps | 0.0919 [0.0797, 0.1035] | 0.0744 [0.0608, 0.0875] | 0.0118 [0.0034, 0.0205] | 0.0293 [0.0214, 0.0370] |
| ZL join doubtful gaps | 0.0974 [0.0837, 0.1102] | 0.0670 [0.0537, 0.0813] | 0.0054 [-0.0027, 0.0133] | 0.0358 [0.0264, 0.0455] |
| IT, all three policies | 0.1022 [0.0890, 0.1143] | 0.0760 [0.0646, 0.0875] | 0.0112 [0.0036, 0.0194] | 0.0374 [0.0285, 0.0459] |

The incremental M2P+LEX ranges cross zero in ZL strict and ZL join; the other two distinct views have positive lower endpoints. These are related measurements of the same manuscript, not four independent confirmations, and no p-value or broad family rejection is claimed. Between-policy comparisons also change eligible sets; this is not a matched-locus causal spacing test.

## Why copying helps familiar tokens but hurts unfamiliar ones

At a length present in the fitting lexicon, every unfamiliar token has lexical probability zero. A 50:50 mixture therefore halves its character-model probability, imposing **exactly one extra bit per unfamiliar token**. This is an algebraic consequence, not a newly discovered manuscript property. The absent-length fallback is exempt.

ZL strict contains 4,159 familiar and 1,523 unfamiliar evaluation token occurrences, classified against each fold's fitting vocabulary. The registered descriptive subgroup scores are pooled bits per character, not equal-folio primary scores:

| Model | Familiar tokens | Unfamiliar tokens |
| --- | ---: | ---: |
| M1P | 1.5205 | 2.3862 |
| M2P | 1.4014 | 2.3390 |
| M1P_LEX | 1.3341 | 2.5451 |
| M2P_LEX | 1.3088 | 2.4979 |

For M2P+LEX, familiar-token improvements save 1,859.55 bits while unfamiliar tokens cost 1,523 extra bits, leaving only 336.55 bits of pooled net improvement. The short-memory mixture saves more on familiar forms; much of that benefit is already captured by longer character context. This does not prove a historical production rule. One length-17 token in ZL join has no fitting-length support and uses its character model unchanged; no such fallback occurs in the other views.

## Generated-text results

Each scored model and pure LEX generated excluded-folio templates with three fixed seeds. All token lengths are preserved. The table shows ZL strict, with minimum–maximum of the three realization means; each metric mean uses 32 resamples. These ranges are not confidence intervals. Novelty is measured over every generated occurrence against its corresponding fitting vocabulary.

| Construction | Window h2 | Within-token paired h2 | Distinct fraction, 256 tokens | Collision probability | Unfamiliar fraction |
| --- | ---: | ---: | ---: | ---: | ---: |
| observed | 1.8371 | 1.8278 | 0.7461 | 0.00387 | 0.2680 |
| M1P | 2.0437–2.0683 | 1.8296–1.8649 | 0.8270–0.8414 | 0.00200–0.00221 | 0.4724–0.4877 |
| M2P | 2.0073–2.0304 | 1.8364–1.8907 | 0.7917–0.8037 | 0.00269–0.00292 | 0.3684–0.3761 |
| M1P_LEX | 1.9775–2.0153 | 1.8188–1.8459 | 0.8015–0.8083 | 0.00244–0.00264 | 0.2302–0.2501 |
| M2P_LEX | 1.9634–1.9825 | 1.8027–1.8506 | 0.7642–0.7715 | 0.00320–0.00358 | 0.1799–0.1853 |
| LEX | 1.9370–1.9639 | 1.7980–1.8244 | 0.7391–0.7493 | 0.00344–0.00395 | 0.0000–0.0000 |

The longer character model improves reuse and novelty relative to M1P in every view, although some local entropy estimates do not improve. Mixtures further reduce distinct-token fractions and increase collisions toward observed levels, but M2P+LEX undershoots observed novelty in every view. M1P+LEX stays closer on novelty while remaining farther from observed token diversity than M2P+LEX. No configuration matches the whole diagnostic profile, and no unregistered composite fit score was optimized.


All 96 pools and 15,360 metric rows are saved, including both window budgets, both within-token budgets, length statistics and resampling ranges. Window h2 is H2−H1 on local windows including spaces; paired within-token h2 uses the actual preceding-character marginal. These generation metrics are not predictive log losses. Pure LEX's novelty is zero except for its one absent-length fallback per seed in ZL join. Observed metrics reproduce E005 exactly; character-model generations use this round's new seeds and are not expected to match E005 realizations.

## Capacity, interpretation and limits

These are increasingly informed baselines, not equal-parameter mechanisms. ZL strict capacity diagnostics across the five fitting folds:

| Model | Character context rows, including backoff | Nonzero lexical cells | Total nominal parameter bound |
| --- | ---: | ---: | ---: |
| M1P | 75–80 | 0–0 | 1800–1920 |
| M2P | 434–471 | 0–0 | 10416–11304 |
| M1P_LEX | 75–80 | 1346–1765 | 3181–3672 |
| M2P_LEX | 434–471 | 1346–1765 | 11749–13056 |

The nominal bound sums character-context counts times alphabet-size-minus-one and, for mixtures, length-specific lexical types minus one. It is not an effective-parameter or description-length estimate; the fixed weight adds no fitted parameter. M2P's improved prediction does not establish morphological units, recoverable content, or superiority to all other models.

The experiment remains adaptive development on previously explored train, with unequal folds, selective exclusions, codepoint units and supplied token boundaries/lengths. It does not test natural stopping, line order, paragraph effects or image reading. Hand, section and Currier annotations have not yet been controlled. No analogous historical-control predictive benchmark has been run, so the ranking cannot be claimed unique to Voynich. The model's lexical branch is a statistical construction, not evidence for a historical copying process or copying percentage.

## Verification and decision

The [validation record](../results/E006/v1/validation.json) confirms all 50 tests pass, including nine new tests for normalization, backoff, whole-token mixing, stable probability sums, unseen penalties, branch sampling, fallback behavior and fitting isolation. Every fitted count, component/token probability, subgroup/aggregate and paired range reconstructs. Every generated token and branch replays exactly. All diagnostic rows satisfy budgets; all summaries reconstruct, and the first resampling replicate replays for every pool. Original E005 predictions and observed diagnostics match exactly. Earlier frozen source/code/protocol/result/report hashes remain unchanged.

Runtime: 58.16 seconds on CPU; about 20.9 MB core outputs before figures. No GPU, Azure resource, new package or ongoing job. No numerical protocol deviation or post-outcome model addition. A transient figure-script write failure was retried without touching numerical results. The verifier preserves its initial validation/test log on repeat audits.


## Artifacts and reproduction

Root results link all six view directories and their hashes. Each contains fitted counts, component/token predictions, generated tokens with branch labels, folio/fold scores, known/novel/fallback subgroup summaries and complete diagnostic samples. See the test log, [model implementation](../src/statistics/joint_models.py), [runner](../tools/run_joint_models.py), [verifier](../tools/verify_joint_models.py) and [figure builder](../tools/plot_joint_models.py).

Run `python tools/run_joint_models.py --output results/E006/reproduction` into a new directory to reproduce the experiment. `python tools/verify_joint_models.py` audits the canonical v1 results without replacing an existing validation record. `python tools/plot_joint_models.py` reads the saved outputs. Core calculations use Python's standard library; figures use the already installed matplotlib. All work stays inside VoynichAI.
