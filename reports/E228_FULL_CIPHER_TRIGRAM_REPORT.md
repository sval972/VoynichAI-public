# E228 — Richer context on the original ambiguous cipher outputs

2026-10-04. Registered gates **{'all_zero_exact': True, 'all_truth_retained': True, 'matching_three_percent_each': True, 'matching_no_worse_bigram_each': False, 'matching_better_other_each': True, 'one_exact_loss_each': True}**, joint **False**. Numerical/source/interface audit passes regardless of recovery gate outcome.

## Question and fixed comparison

E226's unknown-key control supplies already separated components. Here the key is supplied but ambiguous component grouping and lost spaces are handled jointly by E227's qualified graph. Use exactly16already exposed E218passages and original v2 E216cipher outputs under0/3%missing-boundary conditions. No re-encoding, new data selection or language fitting. Frozen E221trigram scores face the archived same-message matching/other-language E216bigram baselines. Canonical23letter normalization is unchanged; ordinary plaintext word spaces are not restored.

Thirty-two source/rate cases produce64matching/other trigram outputs. Per-instance exact factor caching accelerates the unchanged calculations, with explicit ownership/invalid-input/equivalence fixtures. Predictions are parsed before truth metrics; no truth-guided key/score/endpoint tuning.

## Results

| Source | Kind | Missing boundary rate | Model arm | Edits | CER | Exact | Paired old bigram edits | Paired old exact |
|---|---|---|---|---:|---:|---:|---:|---:|
| LA | natural | 0 | MATCHING_TRIGRAM | 0 | 0.000000% | 4/4 | 0 | 4/4 |
| LA | natural | 0 | OTHER_LANGUAGE_TRIGRAM | 0 | 0.000000% | 4/4 | 0 | 4/4 |
| LA | natural | 0.03 | MATCHING_TRIGRAM | 4 | 0.833333% | 3/4 | 2 | 3/4 |
| LA | natural | 0.03 | OTHER_LANGUAGE_TRIGRAM | 7 | 1.458333% | 1/4 | 12 | 0/4 |
| LA | shuffled | 0 | MATCHING_TRIGRAM | 0 | 0.000000% | 4/4 | 0 | 4/4 |
| LA | shuffled | 0 | OTHER_LANGUAGE_TRIGRAM | 0 | 0.000000% | 4/4 | 0 | 4/4 |
| LA | shuffled | 0.03 | MATCHING_TRIGRAM | 44 | 9.166667% | 0/4 | 74 | 0/4 |
| LA | shuffled | 0.03 | OTHER_LANGUAGE_TRIGRAM | 43 | 8.958333% | 0/4 | 59 | 0/4 |
| EN | natural | 0 | MATCHING_TRIGRAM | 0 | 0.000000% | 4/4 | 0 | 4/4 |
| EN | natural | 0 | OTHER_LANGUAGE_TRIGRAM | 0 | 0.000000% | 4/4 | 0 | 4/4 |
| EN | natural | 0.03 | MATCHING_TRIGRAM | 4 | 0.833333% | 2/4 | 10 | 1/4 |
| EN | natural | 0.03 | OTHER_LANGUAGE_TRIGRAM | 44 | 9.166667% | 0/4 | 55 | 0/4 |
| EN | shuffled | 0 | MATCHING_TRIGRAM | 0 | 0.000000% | 4/4 | 0 | 4/4 |
| EN | shuffled | 0 | OTHER_LANGUAGE_TRIGRAM | 0 | 0.000000% | 4/4 | 0 | 4/4 |
| EN | shuffled | 0.03 | MATCHING_TRIGRAM | 41 | 8.541667% | 0/4 | 43 | 0/4 |
| EN | shuffled | 0.03 | OTHER_LANGUAGE_TRIGRAM | 40 | 8.333333% | 0/4 | 75 | 0/4 |

Natural matching3%loss: **LA 0.833333% CER/3 exact, pairedbigram 2 vs new 4 edits; EN 0.833333% CER/2 exact, pairedbigram 10 vs new 4 edits**. Every output, exact mass certificate, truth-retention check and oldbaseline remains available. Improvement against old baseline and discrimination against wrong language are separate gates, and allzero-loss conditions include shuffled/other-language controls. A near-correct total character count is not an exact wholemessage.

## Verification and preservation

All66fixtures pass. Independent reconstruction checks every selected ledger pointer/originalunit/message/lang/kind/rate/token and codebook/mapped model weight. All64outputs replay exact graph fields with the separately qualified cache/graph. Independent editdistance and strata/gates agree. Eight independent literal-catalog forward cases, firstmatching perlanguage/kind/rate, reproduce count,totalmass,bestpathscore/count and truth/selected aggregatedmass. Full64replay uses a sharedqualifiedgraph, and the independentforward subset is not fullindependent64/largelexextrema verification; the E227largelexaudit limit remains explicit.

Guard prepare/search/audit durations **2.64/324.78/351.64s**, no new physical storage events, prior sealed hashes exact. Original encoders/tokens/source roles/negative results unchanged. No new native/CAL/FINAL fitting, GPU, Azure, reset, publication or contact.

## Limits and next step

Known-key/family/source-language practice passages and repeated adaptiveFIT exposure remain major aids. This is an artificial component/channel/context objective, excluding originalfinite-deck/code-choice/rejection probabilities and variable-length calibration; bestsinglepath differs from maximum combinedplaintextmass. Success cannot establish a native codebook, historical key, language or reading. Jointunknownkey-and-parse requires separately qualified objective/search known-answer controls, and broader source groups/language rejection remain unmet. Retain any failed gates without modifying this score or rerunning selected cases.

## Plain-language explanation

**Question.** Does using two preceding letters help when we must also decide how cipher marks are grouped and where some boundaries went missing?

**Approach.** We reused the same practice texts and encrypted outputs, supplied the key, and compared the new calculator with the earlier one. It keeps alternative groupings instead of silently committing to one.

**Findings.** LA 0.833333% CER/3 exact, pairedbigram 2 vs new 4 edits; EN 0.833333% CER/2 exact, pairedbigram 10 vs new 4 edits. The table includes wrong-language and shuffled-letter controls.

**Limitations.** We still supply the key and encoding family. The original language is known for checking the answer; these reused practice passages are easier than Voynich, and a good score alone does not certify meaning.

**Next step.** Test recovery when the key and grouping are both unknown, first with exact small examples and then with separately registered practice texts.

[Protocol](../experiments/E228_full_cipher_protocol_v1.md), strata, [audit](../results/E228/v1/validation.json).
