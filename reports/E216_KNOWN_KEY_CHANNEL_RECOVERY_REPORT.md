# E216 — Supplied-key recovery improves with component and spacing rules

2026-10-04. Complete independently audited adaptive FIT experiment. All five registered recovery gates pass. No native decipherment or unknown-key recovery.

## Fixed mechanism comparison

E212's unrestricted context scorer produced many extra letters and no exact complete messages. E214 showed that most wrong outputs scored above the true stream even after combining alternative paths. E216 tests E215's separately qualified ideal component/separator model on the identical frozen ciphertexts, targets and four context arms. No source, seed, key, context count, coefficient, target length, decoder or model selection changes after registration.

The supplied 23-letter codebooks remain original v1 accepted alternatives and v2 safe alternatives. Ordinary one/two-letter component factors are 17/36 and 19/36; the forced final single letter receives factor 1. A missing internal separator carries its known loss rate, while an observed separator carries one minus that rate. All alternatives remain; no hard component-count cap or epsilon is used. Character context still uses E212's fixed artificial odds.

The 94 messages are 47 natural and 47 shuffled controls, each 120 canonical letters, from previously exposed E087 FIT material. There are 188 unchanged earlier encoder runs, 376 fixed rate/version units, 1,504 outputs and 64 strata. These are an exploratory revision after E212 failures, not fresh validation. Original spacing, spelling, case, punctuation and word boundaries of the source plaintext are not recovered by this declared target. Native/CAL/FINAL/unselected/SeedLing text remains closed.

## Registered results

Every original v2 preserved-space output is exact: **PASS**, all 376 across sources, message kinds and four score arms. Natural .03 matching-context CER improves on E212 in EACH language/version: **PASS**. CER <=10% in EACH: **PASS**. The original truth has positive weight in ALL 1,504 graphs: **PASS**. Matching context beats other-language context in EACH natural .03 language/version: **PASS**. Joint: **PASS**.

| Natural source/version, 3% space loss | Messages | E212 CER% | Channel CER% | Exact messages |
|---|---:|---:|---:|---:|
| LA/v1 | 18 | 50.138889 | 1.851852 | 10 |
| LA/v2 | 18 | 49.861111 | 2.037037 | 9 |
| EN/v1 | 29 | 32.385057 | 1.379310 | 17 |
| EN/v2 | 29 | 34.166667 | 1.839080 | 13 |

Across all rates, versions, kinds and arms, 948 of 1,504 outputs are exact complete messages, versus zero in E212. These repeated outputs share messages and ciphertexts; they are not 1,504 independent documents. The table's character errors remain small but nonzero with space loss: 1.38–2.04%. Complete-message accuracy is lower than character accuracy, and all remaining failures are retained.

All matching-context natural preserved-space messages are exact in both versions in this particular sample. That does not erase original v1 ambiguity proved by E201 or certify all original v1 choices. Under .03, the 45 wrong matching-context natural outputs have selected-stream mass above truth (12 English/v1, 16 English/v2, 8 Latin/v1, 9 Latin/v2). Thus a perfect combined-stream search alone cannot fix those 45 under this score. Additional letters remain in aggregate, and the omitted finite-card/code-selection/rejection model may matter. No such missing factor is tuned here.

This result qualifies a supplied-key decoding mechanism. It does not establish that Voynich used these tables, this mechanism, Latin, English or any particular language. The author-derived tables already incorporate native discovery structure; E205's strict native coverage failures remain. Conditional stream mass is not confidence in meaning or a full original encoder likelihood.

## Verification

All 33 scientific fixtures pass. All 1,504 new output fields, 1,504 disabled-channel original E212 baselines, 64 strata and every gate agree with reconstructed codebooks, model counts/weights, edit distances and aggregates. The full source audit shares E215's exhaustively qualified graph; it does not claim an independently implemented second complete decoder.

In addition, 32 fixed first-natural source/version/rate/arm cases agree with an independent forward calculation using literal codebook matching, separate previous-letter states and plaintext intersection: positive-path counts, total mass, best score/count and known-truth mass all match. This oracle uses neither the production trie nor backward recurrence. Lexical extrema in large source cases are checked through the qualified shared graph only. The precise registration record was written at11:03:32.187606UTC before the primary storage guard started11:03:32.728186UTC. Both primary and audit guards finish with zero new events.

No GPU, Azure, reset, publication or researcher contact. Old E212 failure, all correction versions and reports remain unchanged.

## Next step

Register the bounded E218 hidden-assignment benchmark: supply the family/ordinary structure/language, hide letter assignments from the solver interface, and compare matching with unrelated context under identical starts/budget. Report wrong high-scoring keys and unused-letter ambiguity. E217's exact key kernel is qualified, but source-level unknown-key recovery has not yet been tested.

## Plain-language explanation

**Question.** Can the proposed cipher be read reliably when we already know its letter key and account for how its words and spaces are formed?

**Approach.** We kept the same encrypted test messages and language models, added the separately checked component/spacing rules, and audited every result.

**Findings.** Error drops from roughly a third to a half of the characters to about one or two errors per hundred. Version-2 messages with all cipher spaces preserved are recovered exactly. Missing spaces still cause some wrong letters or extra letters.

**Limits.** We supplied the key and tested artificial ciphertexts made from known passages. This is progress on a mechanism, not a reading of Voynich or restoration of the source's original words and spelling.

**Next step.** Hide the letter assignments and test whether the fixed search can recover them without using the answers.

[Protocol](../experiments/E216_known_key_channel_recovery_protocol_v1.md), all strata, independent forward cases, [audit](../results/E216/v1/validation.json).
