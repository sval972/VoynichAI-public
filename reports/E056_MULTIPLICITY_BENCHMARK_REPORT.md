# E056 - Known-answer multiplicity benchmark

## Plain-language explanation

This test asked whether repeated-letter patterns can recognize languages we already know. For example, a word like abba contains two pairs of letters, regardless of their names or order. We compared these patterns in Hebrew, Arabic, Latin and English, using separate books for learning, calibration and evaluation.

The method contains some information, but it is not reliable enough for a Voynich language claim. The main configuration got21 of32 evaluation samples right and only4 of8 Hebrew samples right. Treating Hebrew final letters as ordinary letters reduced Hebrew success to1 of8. Latin and English samples were sometimes mistaken for Hebrew. None of the four configurations passed its calibration gate, so none was allowed to accept a language identification.

Sorting or reversing the letters inside every word leaves these scores exactly unchanged. That means a high score cannot tell us whether we have recovered readable words or meaningful sentences. The result is valuable because it shows why a nearest-language answer needs controls before we trust it. Next we can test a different preserved signal: how often letters occur overall, while keeping their identities hidden. That will be a new registered follow-up, not a repair of this failed result.

## Method and prospective controls

[Protocol](../experiments/E056_multiplicity_benchmark_protocol_v1.md), [registration](../data/metadata/E056_preregistration.json), [full results](../results/E056/v1/results.json), features.

Eight source views supply10,000 fitting tokens each, with500-token queries from the frozen book roles. The fingerprint uses descending letter-count partitions at exact lengths2..6. Five total-variation distances are averaged equally with exact rational arithmetic and no smoothing. Candidate length floors are50; query floors5. Exact ties cannot become predictions by arbitrary label ordering.

PRIMARY preserves Hebrew final forms and expands Latin ligatures. FINAL_FOLDED folds Hebrew finals; ABJAD additionally removes Latin/English a/e/i/o/u; LITERAL retains Latin ligatures. Each panel contains one view per language. Query source views are fixed during acquisition; inference receives anonymous feature histograms, not true language labels. This is our narrow diagnostic, not a numerical replication of Hauer-Kondrak.

## Results

| Panel | Calibration scorable /16 | Calibration correct /16 | Evaluation correct /32 | Hebrew evaluation correct /8 | Gate |
|---|---:|---:|---:|---:|---|
| PRIMARY |16|6|21|4|Fail: calibration rank errors|
| FINAL_FOLDED |16|7|16|1|Fail: calibration rank errors|
| ABJAD |15|12|24|4|Fail: calibration support|
| LITERAL |16|5|20|4|Fail: calibration rank errors|

All32 evaluation queries in each panel are scorable, and every candidate fits its support floor. The first English-abjad LEV query fails a query length floor; its missing score is retained. The higher ABJAD evaluation count was not selected as a replacement winner. Calibration/evaluation differences are substantial and caution against treating a single book as representative.

PRIMARY evaluation confusion: Arabic7/8 correct, English5/8, Hebrew4/8, Latin5/8. Four Hebrew queries rank Arabic first; three Latin queries and one English query rank Hebrew first. Folding final forms changes both Hebrew queries and the Hebrew candidate, so the sensitivity does not isolate a one-sided causal effect or establish that preserving finals is historically correct.

The registered threshold requires all16 calibration queries to rank their true language first and a strict distance gap against the absent-language controls. The initial rank/support conditions fail, so every threshold is unavailable. All evaluation queries are therefore unaccepted. Zero accepted false positives here reflects complete abstention, not a successfully calibrated detector. Full closed/absent distances remain saved for every scorable query; removing the true candidate is an open-set stress test, not a real sample of all unknown languages.

## Invariance and interpretation

All104 distinct feature sets (8 candidates,96 query blocks) remain identical under within-word reversal, within-word sorting and a fixed character bijection. Such controls demonstrate an identifiability limit: multiplicity ignores order by construction. They are not proof that historical scribes used any of these operations. Neither the ranking errors nor successful rankings identify the manuscript's language, cipher, sounds or semantics.

These counts describe dependent blocks from five related books and four specific editorial editions. They are not independent-language accuracy estimates, p-values or posterior probabilities. No native corpus, main Voynich holdout or dictionary decoder was accessed. E055 role assignments and source records remain unchanged.

## Verification and next step

Thirteen scientific tests pass. Independent equality-class reconstruction checks640,000 word-feature operations,8 candidate features,96 query features,104 invariance sets,1,337 exact distances and192 panel/query decisions. The verifier uses shared-probability overlap to reconstruct total variation, distinct from the production absolute-difference formula. All1,820 prior hashes remain intact. [Validation](../results/E056/v1/validation.json). CPU run2.67seconds; no GPU/Azure or active job.

Keep native language interpretation blocked. [E057 design](../experiments/E057_design_brief.md) proposes a limited complementary rank-frequency signal with fixed weights and newly frozen disjoint query blocks. This is an adaptive follow-up within the same related books, not independent confirmation. The failed E056 result must remain the baseline.
