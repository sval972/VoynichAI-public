_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E270 — High historical decoding accuracy does not imply better surface prediction

2026-10-04. Scientific checks **PASS**; all three registered density predictions **FAIL**. Both composed canonical/channel models predict the original written strings worse than their direct RAW counterparts. Their relative advantage is greater on altered strings. E269's 94/95 correct expansions remain valid under its known-mechanism setup, but do not establish a better generative explanation of the historical surfaces.

## Comparison and complete probabilities

Reuse E269's exact complete-observation evidences on the same 100 originals, 100 fixed permutations and 100 sentinels. Fit five new RAW Unicode order-two EOS sources on only corresponding training facs words, with the same additive 1/10 rule. The second RAW prior is a fixed 9/10 count-plus-1/2 RAW vocabulary plus 1/10 RAW source. Pair it with the same canonical mixture, and pair RAW_M2 with OPEN_M2. No source text, fold, word unit, case, Unicode or old result changes.


## All original words, with full support

All 100 originals have positive probability under both members of each pair; no conditional support filtering is needed here. Lower bits mean better observed-string prediction. All 72 selected page-event identifiers and per-case/group metrics are retained.

| Model | Original words | Page events | Mean bits/surface | Equal-page mean |
|---|---:|---:|---:|---:|
| OPEN_M2 | 100 | 72 | 16.394700 | 16.617055 |
| RAW_M2 | 100 | 72 | 13.109074 | 13.349250 |
| LEX90_M2_10 | 100 | 72 | 14.762602 | 15.019280 |
| RAW_LEX90_M2_10 | 100 | 72 | 12.188099 | 12.350463 |


## Altered-string contrast

Use the 67 genuinely altered permutations, paired with their own original targets; all have finite probabilities in both models. Positive gain below favors the composed model over RAW. The 33 identical permutations remain in all records but do not enter this changed-only contrast.

| Pair | Mean gain on paired originals | Mean gain on their altered strings |
|---|---:|---:|
| OPEN_M2 minus RAW counterpart | -3.510258 | 4.923185 |
| LEX90_M2_10 minus RAW counterpart | -2.695796 | 5.085668 |

The third prediction fails in both pairs. The composed source is comparatively more permissive on these altered strings. They may accidentally be valid words; this is not a semantic false-acceptance rate. It does reinforce E269's warning that broad support and high word posterior can accompany poor explanation of actual writing.

All 100 sentinels have zero probability in both models. Equal-label odds are undefined for those both-zero cases and remain None; no epsilon or favorable finite score replaces them. For finite cases, Pcanonical/(Pcanonical+Praw) is an exact posterior over these two declared model labels with equal priors, **not** a probability of meaningfulness, a real historical family or a correct reading. No cutoff is adopted.

## Correctness and operations

All 46 scientific fixtures pass (14 new density tests plus the sealed Unicode source's 32). RAW complete-word mass through length four plus surviving length-five mass accounts for probability one over 7,812 toy cases. Independent counters reconstruct all five RAW fits, 8,270 contexts and 61,934 vocabulary count records. Independent arithmetic reproduces every one of 600 new RAW Fractions, 600 reused canonical evidences, NLL/gain/closed-label-posterior records, references/folds, group metrics, paired target sets and predictions. Prior seals pass.

Primary 8.62 seconds; independent audit 47.59 seconds, no physical storage events. No GPU, Azure, new source, native/protected text, reset, contact or publication.

## Decision and next discriminator

Preserve all three failures. Do not use the 95/100 recovery number to adopt a native abbreviation system, language, units or sounds, and do not compensate by selecting a favorable score or tuning source mixtures.

A concrete estimator issue deserves a separate test: E267's action weights count literal characters globally, even where a competing longer expansion cannot occur. Counts for variable-length actions therefore represent different opportunities. That heuristic is mathematically normalized, but need not estimate actual conditional choices well. A source-free example can expose the distinction. A later registered experiment should fit choices only over their available alternatives on training annotations, with fixed regularization and numerical checks, then test unchanged held cases/source priors. Improved training fit is not a held-page success; failure must remain visible. Independent period semantics and physical glyph evidence remain separate project priorities.

## Plain-language explanation

**Question.** Does a model that often guesses the expanded answer also explain the original written text better than a simpler model?

**Approach.** We compared the full probability of each observed spelling under our abbreviation model and a direct model of written characters, using identical held examples.

**Findings.** The direct models predicted the real spellings better. Our abbreviation model had a relative advantage on the altered strings instead. The earlier 95/100 answer recovery remains true, but is not enough to establish the model as the best explanation.

**Limitations.** We used one known historical system with extra aligned training information and the same developmental pilot. This does not test a Voynich translation or reject all abbreviation systems.

**Next step.** Test a specific problem in how abbreviation opportunities were counted, while keeping independent evidence about signs and meanings necessary for any decipherment.
