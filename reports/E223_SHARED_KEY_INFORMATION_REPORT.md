# E223 — One versus four messages sharing an unknown key

2026-10-04. Registered gates: **{'pooled_matching_ninety_percent_each': True, 'one_exact_pooled_request_each': True, 'pooled_matching_above_other_each': True, 'pooled_matching_above_short_each': True, 'all_restarts_converged': True}**. Joint shared-key gate: **True**. All numerical/interface verification passes.

## Question and fixed intervention

E222's trigram search misses better true keys in seven natural examples and also finds one wrong key above truth. This experiment tests additional information while keeping the trained score, starting guesses and search budget fixed within each comparison.

Exactly the four previously exposed E218 natural 120-character messages per language and their matched shuffled versions are reused. Each of four newly registered label permutations per language applies one shared key to all four messages. SHORT supplies the first message; POOLED supplies four separate streams (480characters), with no cross-message trigrams. The same four starts, based only on the first short message plus three fixed random starts, serve both sizes and both kinds. Both language arms share those starts. Cap100/strict swaps/lexical ties/endpoint selection remain fixed. No E222 warm starts or true-key hints are supplied.

## Results

| Language | Kind | Size | Model arm | Correct characters | Aligned agreement | Exact complete requests | Exact source-message evaluations |
|---|---|---|---|---:|---:|---:|---:|
| LA | natural | SHORT | MATCHING | 298/480 | 62.083333% | 0/4 | 0/4 |
| LA | natural | SHORT | OTHER_LANGUAGE | 122/480 | 25.416667% | 0/4 | 0/4 |
| LA | natural | POOLED | MATCHING | 1920/1920 | 100.000000% | 4/4 | 16/16 |
| LA | natural | POOLED | OTHER_LANGUAGE | 1138/1920 | 59.270833% | 0/4 | 0/16 |
| LA | shuffled | SHORT | MATCHING | 62/480 | 12.916667% | 0/4 | 0/4 |
| LA | shuffled | SHORT | OTHER_LANGUAGE | 20/480 | 4.166667% | 0/4 | 0/4 |
| LA | shuffled | POOLED | MATCHING | 277/1920 | 14.427083% | 0/4 | 0/16 |
| LA | shuffled | POOLED | OTHER_LANGUAGE | 152/1920 | 7.916667% | 0/4 | 0/16 |
| EN | natural | SHORT | MATCHING | 324/480 | 67.500000% | 0/4 | 0/4 |
| EN | natural | SHORT | OTHER_LANGUAGE | 84/480 | 17.500000% | 0/4 | 0/4 |
| EN | natural | POOLED | MATCHING | 1920/1920 | 100.000000% | 4/4 | 16/16 |
| EN | natural | POOLED | OTHER_LANGUAGE | 869/1920 | 45.260417% | 0/4 | 0/16 |
| EN | shuffled | SHORT | MATCHING | 66/480 | 13.750000% | 0/4 | 0/4 |
| EN | shuffled | SHORT | OTHER_LANGUAGE | 58/480 | 12.083333% | 0/4 | 0/4 |
| EN | shuffled | POOLED | MATCHING | 431/1920 | 22.447917% | 0/4 | 0/16 |
| EN | shuffled | POOLED | OTHER_LANGUAGE | 222/1920 | 11.562500% | 0/4 | 0/16 |

Natural matching results: **LA SHORT 62.083333% agreement/0 exactrequests; LA POOLED 100.000000% agreement/4 exactrequests; EN SHORT 67.500000% agreement/0 exactrequests; EN POOLED 100.000000% agreement/4 exactrequests**. Pooled natural matching score certificates: **{'observed_correct': 8}**. Every individual key/request, unused-symbol ambiguity, exactness, output and score certificate is retained. Correctly recovered observed assignments can still leave unobserved letters undetermined.

The four permutations repeatedly evaluate the SAME source messages. Pooled totals per language contain16source-message evaluations, not16independent new messages or manuscripts. SHORT's first message is also part of POOLED; aggregate agreement across different target collections cannot by itself isolate which source passages are easier. This comparison explicitly adds evidence under a shared key; it is not the same task as four independently changing keys. Source family, component structure, alphabet and language remain supplied.

## Independent verification and preservation

All26 scientific fixtures pass. Independent preparation reconstructs every source pointer, hidden-label assignment, request, ledger and short-only start seed. All256 searches reproduce qualified-kernel best-step replay; every accepted trajectory score/ratio and all **64,768** final neighbors reproduce independent literal scoring within separate streams. There are **3884** independently scored trajectory points and **982652** total proposals. Exact endpoint selection, truth-score categories, observed-key/character metrics and all five gates agree. Complete large-key proposal replay shares the separately qualified E220 kernel; it is not a second independent search algorithm. Main inputs exclude the audit truth ledger and source passages.

Guarded preparation takes **2.64s**, search **472.72s**, audit **553.03s**. No new physical storage events. Prior sealed experiments and failures remain unchanged. No new source/context fitting, native/CAL/FINAL, GPU, Azure, reset, publication or researcher contact.

## Limits and next step

This is an adaptive capacity control on already exposed FIT passages. It cannot establish an actual Voynich shared key, historical encoding, language, sound map or restored word spaces. Population progress percentages are not inferred from aligned character agreement. Neither the controlled trigram score nor local convergence ensures global or correct recovery. A shared-key success would qualify only its explicit supplied-information condition; a failure must remain and guide a separately registered optimizer or longer-message test. Choose that next test after reviewing all result strata and certificates, without changing this run's budget or accepting a fluent-looking answer.

## Plain-language explanation

**Question.** Does seeing more text under the same hidden key help us recover it?

**Approach.** We compared one message with four messages, giving the search the same starting guesses and rules. We checked every result and kept wrong-language and shuffled-text controls.

**Findings.** LA SHORT 62.083333% agreement/0 exactrequests; LA POOLED 100.000000% agreement/4 exactrequests; EN SHORT 67.500000% agreement/0 exactrequests; EN POOLED 100.000000% agreement/4 exactrequests. The table records every condition and whether entire requests or individual messages were exact.

**Limitations.** We reuse the same few practice texts and supply the language and encoding structure. These conditions are easier than deciphering Voynich, and extra text does not guarantee that the search reaches the best answer.

**Next step.** Use the remaining search-versus-score failures to register the next controlled recovery test. No manuscript translation is claimed.

[Protocol](../experiments/E223_shared_key_information_protocol_v1.md), all key results, [independent audit](../results/E223/v1/validation.json).
