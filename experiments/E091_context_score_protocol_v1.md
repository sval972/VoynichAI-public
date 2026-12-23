# E091 — Candidate-constrained contextual order score, v1

Registered 2026-09-27 before computing the new score. Exploratory audit on already exposed E090 groups, all3 positions and all3 frozen models. No new fitting selection, parameter, native text or language search.

## Truth-free score and matched references

For each language/model/position/source group, preserve E090 query segments and their lexically sorted candidate sets (UNK singleton when absent). The score engine receives only segment IDs, token IDs and candidate lists, plus the frozen model; no target words, correctness flags or original within-word letter order. These candidates assume the known identity key and supplied language. This assumption must remain explicit.

For each segment let P_C be the exact maximum contextual path probability under unchanged E064 decoder, including BOS and no EOS. Let P_U be the product of maximum unigram probabilities at every candidate position. For a source group multiply segment P_C and P_U, then report S=log(P_C/P_U)/N for N queried tokens (natural log). Empty groups have no score and remain explicit. No candidate insertions or new UNK handling. P_U is invariant under candidate-record permutations. Rank comparisons use exact rational P_C products, not floating S; logarithms are descriptive only. Preserve a hash of each exact group rational product and all segment probabilities/paths sufficient to reconstruct it.

Repetition0 is actual order. Repetitions1..99 independently shuffle candidate records within each original E090 segment. Use random.Random(910000+10000*language_index+1000*position_index+repetition), language order LA,EN and position order PREFIX,MIDDLE,TAIL. One RNG traverses all query segments in original order per language/position/repetition. The same permutations apply to every model. Preserve every permutation, candidate identity, chosen path, exact segment probability and tied-optimal-path count. Duplicated permutations are allowed and retained; singletons remain unchanged. No searching for strong or weak controls.

For each source group record numbers of99 reference scores greater than, equal to, or below actual score. Report conservative conditional rank fraction (1+number greater-or-equal)/100, natural score minus mean reference score, min/median/max references and all-tied flag. Rank fraction is a conditional order-randomization diagnostic under within-segment exchangeability, not translation confidence or a calibrated probability of meaning. Preserve exact ties; all-UNK and invariant cases must not appear significant. Summaries by language/model/position include counts beating all99, rank numerators1,2–5,6–10,11–50,51–100, and all-tied counts. No inferential alpha, chosen language winner, multiplicity-adjusted significance claim or pooled independent-group p-value.

## Predictions and boundaries

Natural order may outperform permutations for some source-matched models even when contextual decoding adds few correct words; most candidate sets can be singleton while their ordered sequence still carries contextual information. Poor vocabulary, source mismatch and short groups may weaken or reverse evidence. Formulaic overlap and position may affect ranks. Retain failures and ties. A score that distinguishes this order-disruption family need not reject character redistribution, adversarial candidate-rich strings, alternative languages, key-search overfitting or all nonsensical texts. Any later search over models/keys/languages needs its own null and multiplicity controls.

## Execution and verification

Freeze score input requests, model references and code before scoring. Existing model/selection exposures are acknowledged; this is adaptive methods development. Independent verifier reconstructs candidate requests from E090, regenerates every permutation, checks candidates using count vectors, verifies exact full-path probabilities/ties, unigram products, rational group products/hashes, rank counts and summaries. Tests include target-blind interface, exact ties, all-UNK, singleton segments, unigram invariance and constructed order-sensitive sequences.

CPU expected5–15minutes including verification; hard10minutes per language/model/position checkpoint. First checkpoint measures runtime before remaining work. Preserve completed checkpoints and stop between them if interrupted; failed directories retained. New storage target<200MB (compressed detailed paths), hard stop250MB. No GPU/Azure. Notify before start. Plain-language report and local commit; all prior seals checked.
