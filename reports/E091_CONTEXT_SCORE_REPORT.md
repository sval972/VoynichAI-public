# E091 — Candidate-constrained contextual order evidence

Completed 2026-09-27, America/Chicago. Exploratory score audit on already exposed E090 source groups; no native text, language search or decipherment.

## Plain-language explanation

A dictionary score cannot tell whether matched words are in a sensible order. We tested an additional score that asks how well the available word candidates fit together in sequence. It never receives the correct answers.

For each passage group, we compared its actual order with99 shuffled versions containing exactly the same candidate words. Source-matched English models strongly favor actual order in most groups. Latin also often favors actual order, even though context changes very few final word guesses. That is useful: recognizing order and resolving an ambiguous word are different abilities.

This is a methodological advance, not a Voynich breakthrough. The language and artificial letter key are still supplied. We have tested one disruption family, not every way to generate misleading text. Choosing whichever model gives the nicest score can also inflate the impression of evidence, so the next step is to audit model selection and simple failure cases before applying this approach more broadly.

## Frozen score

[Protocol](../experiments/E091_context_score_protocol_v1.md) fixes all E090 groups/positions and three existing models. Requests contain only candidate lists, token IDs and segment/group labels; the scoring interface has no target words or correctness fields. Candidate construction itself assumes the known identity key and supplied language. No candidate insertion, new fitting selection or parameter tuning occurs.

For each source group, P_C is the product of exact maximum contextual path probabilities over its fixed segments. P_U is the product of maximum unigram probabilities over the same candidate positions. The descriptive score is log(P_C/P_U) divided by the number of query words. Ninety-nine seeded within-segment candidate-record permutations preserve every candidate set and the unigram product. All models receive the same orders.

Rank comparisons use exact rational products. The recorded rank numerator is1 plus the number of references at least as high as actual order, out of100; exact ties count conservatively. This is a conditional order-randomization diagnostic, not a probability that a reading is meaningful or correct. No inferential alpha or multiple-testing significance claim is made.

## Actual order versus99 references

Each cell is the number of source groups whose actual score strictly exceeds every one of99 references, divided by the number of source groups. Groups, positions and models are dependent comparisons.

| Query / fitting model | Beginning | Middle | Ending |
|---|---:|---:|---:|
| Latin / PREFIX | 6 / 7 | 5 / 7 | 3 / 7 |
| Latin / BALANCED | 7 / 7 | 6 / 7 | 6 / 7 |
| Latin / BIBLE | 2 / 7 | 1 / 7 | 1 / 7 |
| English / PREFIX | 65 / 65 | 65 / 65 | 62 / 65 |
| English / BALANCED | 64 / 65 | 60 / 65 | 58 / 65 |
| English / BIBLE | 15 / 65 | 14 / 65 | 23 / 65 |

All648 model/position/group rank rows are preserved, including weak and reversed comparisons. No source group is all-tied in this particular dataset; synthetic all-UNK and invariant fixtures correctly produce rank100/100 rather than evidence. The minimum attainable fraction is1/100, not zero.

Observation: source-matched contextual models distinguish actual order from these matched shuffles much more often than the biblical models. This is true even for Latin, where context changes few word predictions. Most candidate sets can have only one option while their sequence still contains learned transition information; word recovery improvement and order evidence therefore need not track each other.

## Why raw score thresholds are inadequate

All nine Latin model/position median actual scores are negative, despite substantial matched-reference separation in several comparisons. For example BALANCED Latin beginnings have median score-0.309 but actual order beats all99 references in all7 groups. BALANCED English endings also have a slightly negative median score(-0.022) while58/65 groups beat all references. A zero cutoff would therefore miss many of these conditional order effects.

This observation does not justify choosing a different cutoff from the current data. Vocabulary gaps, model domain, UNK treatment, passage position and source structure affect absolute scores. The next audit will explicitly test vacuous-candidate cases and replay model selection inside each reference comparison.

## Verification and interpretation limits

Independent verification reconstructs candidates from fitting count vectors, checks the target-free request schema, regenerates every permutation, and uses a separate exact full-path decoder. It verifies137,100 paths containing3,330,000 candidate-position predictions,64,800 exact group-product hashes and648 rank rows. Twelve tests and4,694 prior sealed unique hashes pass. [Validation](../results/E091/v1/validation.json). Detailed outputs occupy about27 MB before final verification/report metadata.

The source works and query outcomes were already exposed in E090; this is an adaptive methods audit. No native train/validation/test changes occurred. These ranks do not reject all nonsense, identify a language, validate a proposed key, distinguish all possible ciphers or prove translation accuracy. Shared formulas can contribute genuine order predictability without making the benchmark representative of Voynich.

E081 established that the current bag-based key-search request is invariant under whole-word order permutations. That suggests a useful future design: preserve all order-blind fitting/search choices while testing order conditionally. It does not excuse selecting a language/model/key using the same order score and then comparing against references that omit that selection. [Next audit](../experiments/E092_design_brief.md).
