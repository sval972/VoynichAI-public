_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E257 — Fixed additional starts at two audited practice-key traps

2026-10-04. All correctness checks pass; the joint escape prediction is **PASS**. Of64additional frozen trials across two conditions, 21return the exact four-message reading. Final choices use only maximum objective score and the preregistered tie rule, not truth or character errors. Every trial, including failures and old control replays, remains saved.

## Fixed pair, starts and supplied information

E254certified E249Englishreplica1matching-profile endpoints at3%loss(index0)andzero(index5)as suboptimal full single-swap traps:0improving/3equal/250worse neighbors each, known truekey higher. E257uses the same book, original streams, normalized E221Englishtrigrams dividedby23, supplied true120-letter message lengths and qualified E232strictly improving conditional searchcap100. MatchingEnglishprofile is supplied as extra diagnostic knowledge. No cross-language choice, new source fitting, stronger moves, pruning, truekeyinitialization or candidate table-matching was introduced.

Exactly32complete23-target permutations were generated using the frozen namespace, PythonRandomandSHA256seed recipe; actual keys/runtime/hashes/localcommit were frozen before trials. The same32starts entered both loss conditions; duplicates would have been preserved. Generator inputs exclude book, source, truth and previous outcomes. Four old rate-specific starts were replayed exactly percondition, giving36trials each/72total. Old selected endpoints remain among the candidates, guaranteeing nondecreasing selected score, **not** nondecreasing reading accuracy.

## Results on both fixed conditions

| Request | Loss | Old matching-profile errors | New exact trials | Chosen trial and kind | Chosen errors | Exact four-message reading | Observed key agreement | Possible key agreement |
|---:|---:|---:|---:|---|---:|---|---:|---:|
| 0 | 0.03 | 367 /480 | 10 /32 | 5 (new_common_random) | 0 /480 | True | 100.000000% | 95.238095% |
| 5 | 0 | 358 /480 | 11 /32 | 27 (new_common_random) | 0 /480 | True | 100.000000% | 100.000000% |

Each error denominator is four120-letter messages. Conditional stop flags, individual errors/exactness and key metrics for every trial are in trial_metrics.json. Observed-key agreement concerns symbols in the supplied truth passages; possible-key agreement also includes symbols that can appear in alternative readings. An exact text does not automatically identify all23target assignments, nor the historical cipher. Shared starts and plaintexts couple the two conditions;64trials are not64independent texts or a confidence calibration. The two adaptive oldsource works/languages and E243group selection limits remain.

| Registered diagnostic prediction | Result |
|---|---|
| at_least_one_new_exact_reading_each | PASS |
| all72_conditional_stops | PASS |
| chosen_exact_both | PASS |

## Complete audit and stopping limits

All150overlapping fixtures pass:145retained kernel/helper/graph contracts plusfive source-free start contracts. The auditor independently regenerates32starts without the production preparer, verifies eight exact old-control replays and all source/request/freeze hashes, and replays all72qualified searches. It directly reconstructs context factors, accepted-move score envelopes and all1352trajectory points. All18216conditional endpoint swaps agree with stopping flags.

Independent literal numerical parsing verifies296message records:72endpoints and two truekeys, fourmessages each. It checks path counts, total/best weights, best ties, selected-string weights/conditional masses and best-path products. Sixteenqualified independent lexical calls check chosen and true-key readings. Other large lexical extrema retain shared qualified-kernel limitations; no full-neighborhood or global certificate is claimed for the new endpoints. E254's fullswap certificates apply to the old endpoints only.

The known truekey reading floor remains exact under these supplied assumptions. Better scoring is not a general accuracy guarantee; ambiguity and score errors can survive stronger search. These trials test initialization basins of this exact objective and decoder, not robustness to unknown language, stopping length, encoder, glyph inventory, source works or original spelling/word restoration.


## Decision and next work

Use the two complete trial inventories to separate reachable better basins from persistent failures. Retain the preregistered negative predictions where applicable. Do not tailor another seed set to an observed answer or extrapolate practice successes to the manuscript. Any broader robustness test needs a prospectively fixed source/key batch and budget; any new endpoint-neighborhood claim needs its own frozen full reparse audit. In parallel, E256/E258diagnose fixed-book constraints on unchanged TRAINrepresentations; independent historical units and semantic evidence remain unresolved.

## Plain-language explanation

**Question.** Could the decoder's earlier wrong answers come from starting its search in the wrong place?

**Approach.** We tried32new starting keys, frozen before any results, on each of two failed practice cases. We also replayed the old starts and independently checked all72runs.

**Findings.** The table shows how often the new starts recovered the known text and what the decoder selected using its score alone. All successes and failures are preserved.

**Limitations.** These are artificial encrypted passages. We supplied their language model and true lengths; neither is known for Voynich. Even a perfect practice answer would not identify the manuscript's language or meaning.

**Next step.** Test the remaining search limitations on fixed controls while separately resolving which writing rules actually fit the manuscript and seeking external evidence for meaning.

[Protocol](../experiments/E257_frozen_multistart_escape_protocol_v1.md), actual-start freeze, all trial metrics, case choices, [audit](../results/E257/v1/validation.json).
