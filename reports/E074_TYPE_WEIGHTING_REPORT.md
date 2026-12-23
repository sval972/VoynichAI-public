# E074 - Distinct-bag weighting diagnostic

2026-09-24. [Protocol](../experiments/E074_type_weighting_protocol_v1.md). Fixed-key rescoring only; no new optimization, corpus interval or native data.

## Plain-language explanation

The previous score counted every repeated word separately. We tried counting each different collection of letters once. This stops a frequently repeated misleading form from earning the same reward again and again.

That change helped the Hebrew example: the wrong key now scores 325 matches, while the correct key scores 330. It also removed the single-swap improvements found around the correct Arabic and Hebrew keys. But it did not solve everything. One Hebrew swap still ties, and three rare English swaps still tie.

We have only changed how existing answers are scored. We have not yet asked the search program to find new answers using this score. The available Hebrew candidates still contain no exact key, so rescoring cannot select one. Next we will examine the separate final-letter clue in controlled texts, before deciding how to combine constraints and scoring.

## Definition and fixed comparisons

A bag is the unordered multiset of symbols in one word. Different spellings with the same letter counts share a bag. The original score weights each bag by its occurrence count; the alternate score assigns every distinct encrypted bag weight one. Bijective substitution preserves bag equality. The dictionary and every text-normalization rule remain unchanged.

All eight search outputs per view from E071/E072 were rescored, retaining duplicate keys as distinct labeled runs. The known key was included only as a reference and excluded from selection unless independently produced by a search. Ties prefer the smaller search budget, then lower start. Candidate selection uses estimation scores only. Both existing evaluation intervals are already exposed; their results here are descriptive diagnostics, not new confirmation.

## Effect on the known counterexample

| View | Distinct estimation bags | True-key type hits | Selected-candidate type hits | Selected run |
|---|---:|---:|---:|---|
|Arabic|833|274|75|50,000 proposals, start 2|
|English|405|241|241|5,000 proposals, start 3|
|Hebrew, final forms distinct|778|330|325|50,000 proposals, start 0|
|Latin, expanded ligatures|965|320|320|5,000 proposals, start 0|

The E072 Hebrew selected key's +43 occurrence-hit advantage becomes a -5 distinct-bag disadvantage. This supports the specific repeated-form explanation. It does not establish that type weighting identifies the correct key globally.

The Hebrew key with the best type score among searched candidates remains the partly wrong E072 key. No searched Hebrew candidate is exact. English selects the older partly wrong key because it ties the exact newer key and the registered tie rule prefers the smaller budget. Thus score equality must not be converted into certainty about rare letters. Latin's tied selected runs encode the same correct key. Arabic's large remaining gap indicates that rescoring these candidates alone cannot fix its search failure.

## Complete one-swap neighborhoods

| View | Better / tied under occurrence score | Better / tied under type score |
|---|---|---|
|Arabic|2 / 0|0 / 0|
|English|0 / 3|0 / 3|
|Hebrew|3 / 0|0 / 1|
|Latin|0 / 0|0 / 0|

These are estimation results. The surviving Hebrew tie swaps ט and צ: both keys hit 330 distinct bags, although the swapped key gains 41 occurrence hits. It loses 13 and 19 type hits on the two evaluation intervals. No improving or tied type-score neighbor remains around the Arabic, Hebrew or Latin true key on either evaluation interval; English retains three ties per interval, not necessarily the same swaps.

There are 8 unique searched keys each for Arabic, English and Hebrew, and 5 for Latin. All 1,595 true-key pair swaps and all 108 candidate/stage rows are preserved. Local neighborhood success is not a global search guarantee, unknown-language rejection rule or evidence that the manuscript obeys this cipher model.

## Next decision

Type weighting is a justified candidate for a separately registered search intervention. Its annealing scale, initialization and prospective evaluation interval must be explicit; no hidden tuning follows this diagnostic. [E075 design](../experiments/E075_design_brief.md) first addresses the independent final-form clue: whether a five-symbol set with at most one member per word is identifiable and specific in these controls. No Voynich symbol mapping is proposed.

## Verification

Six scientific tests pass. Independent integer-count-vector verification checks 108 candidate/stage rows, 252,000 occurrence predictions and 4,785 staged neighbor scores. Occurrence scores reproduce E073 and relevant E071/E072 records exactly. All 2,968 prior hashes remain intact. Analysis took 9.41 seconds; no active job, GPU or Azure requirement. [Validation](../results/E074/v1/validation.json).
