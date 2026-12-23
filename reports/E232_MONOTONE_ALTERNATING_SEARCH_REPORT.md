# E232 — A provably improving key/reading search with explicit stopping limits

2026-10-04. Six correctness gates: **{'all_independent_fixedreading_scores_choices': True, 'all_inverse_context_channel_factors': True, 'all_monotone_reparse_envelopes': True, 'all_trajectories_endpoints_exact': True, 'conditional_vs_full_global_certificates': True, 'zero_empty_tie_cap_fixtures': True}**. Joint mathematical qualification: **True**.

## Question and method

Testing every full-alphabet key swap with a fresh parse is expensive. The new search alternates two exact steps: choose a best reading under the current key; improve the key while holding that reading fixed. It then parses again. The selected path's channel factor is unchanged by letter relabeling, so every accepted step satisfies new full best-path score >= old score * fixed-reading improvement ratio > old score. This is exact monotone ascent of the maximum-path product, without a total-path-mass or combined-plaintext-mode guarantee.

The inverse key supplies the chosen reading's base-label stream. Qualified E220 scores its initial/pair/triple counts within each separate message. Strict best swap and lexical pair ties are fixed before execution. All readings, context/channel factors, ratios, reparsing gains and keys are recorded. Unreadable cases retain zero/no answer and an unknown conditional-convergence status; empty messages contribute the identity score.

## Results and independent checks

All 62 fixtures pass. All **12,420 searches** on 2,070 previously qualified source-free instances match independent literal per-position context calculations, swap choices, inverse/channel factors and full-path references. The audit checks **15,870 trajectory points**, **35,298 fixed-reading proposals** and **37,260 full endpoint neighbors**. It imports no production scoring/search kernels; exhaustive full-path references come from sealed E229.

| Context order | Endpoints below the global best | Conditional stops with a full-neighbor improvement |
|---|---:|---:|
| 2 | 590 | 484 |
| 3 | 740 | 616 |

There are **378 accepted steps** where reparsing adds a strict improvement beyond the fixed reading, and **4104 unreadable search cases**. The **1,100 conditional stops with full improvements** remain: a key swap may help only after changing the reading. Thus conditional convergence is neither full-key-neighborhood convergence nor global optimality. These are dependent counts in deliberately constructed examples, not probabilities for natural text or Voynich. Trying every six-key starting point also does not establish practical full-alphabet recovery.

Guarded primary **14.61s**, audit **49.69s**; no new physical storage errors, prior sealed hashes exact. No corpus/native/CAL/FINAL/GPU/Azure/reset/download/publication/contact.

## Next step and limits

Register the actual-cipher unknown-key benchmark with fixed starts and budget, preserving this stopping limitation. Its zero-loss controls must reproduce the earlier separated-label search; missing boundaries add grouping uncertainty. Include known-answer recovery, wrong-profile/shuffled controls and specified full-neighbor diagnostics. Even success would remain a supplied-family practice result, not a historical key or translation.

## Plain-language explanation

**Question.** Can we improve a guessed key without recalculating every alternative reading for every possible change?

**Approach.** First choose a reading, then improve the key for that reading, then consider the readings again. We prove that every accepted step improves the score and check tiny examples exhaustively.

**Findings.** Every calculation checks out, but 1,100 searches stop while a better key-and-reading combination is still nearby.

**Limitations.** A stopped search can still be wrong. The score also does not certify meaning or show how Voynich was written.

**Next step.** Test the search on encrypted practice passages with an unknown key and uncertain grouping, while measuring its remaining failures.

[Protocol](../experiments/E232_alternating_key_parse_protocol_v1.md), [summary](../results/E232/v1/summary.json), endpoint certificates.
