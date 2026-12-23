# E073 - Exact certificates for misleading dictionary matches

2026-09-24. [Protocol](../experiments/E073_dictionary_counterexample_protocol_v1.md). Post-result diagnostic on already selected artificial controls; no optimization or new text selection.

## Plain-language explanation

We traced why the partly wrong Hebrew alphabet beat the real alphabet on the learning passage. It gained 77 dictionary matches and lost 34, for a net gain of 43. Most gains came from repeated versions of just three word forms: they contributed 59 of the 77 gains. The program was rewarded repeatedly for the same misleading pattern.

That advantage disappeared in both evaluation passages: the wrong key lost 57 and 53 matches. This helps explain why a convincing score on one text can fail elsewhere. The dictionary is incomplete, and the subject matter of a passage changes which missing words repeat.

We also found three rare English-letter swaps that tie the correct key's learning score. Those swaps really change words; they are not simply letters that never occur. The current score cannot distinguish them on that passage.

The next study will test whether counting each distinct letter-bag once reduces the repeated-form problem. This is a proposed scoring change, not an established solution. None of the alphabets in this report is a Voynich reading.

## Exact Hebrew decomposition

The selected E072 mapping makes one four-symbol cycle: U+05D8 to U+05E6 to U+05E1 to U+05E3 to U+05D8 (ט, צ, ס, ף). These are errors relative to the known artificial-control plaintext alphabet. All other 23 symbols are correct.

| Stage | True-key hits | Wrong-key hits | Gained hits | Lost hits | Net difference |
|---|---:|---:|---:|---:|---:|
|Estimation, 3,000 words|1835|1878|77|34|+43|
|Evaluation 1, 2,000 words|1418|1361|8|65|-57|
|Evaluation 2, 2,000 words|1415|1362|8|61|-53|

The leading gained target types are יטמא (22 occurrences), וטמא (21), and טמא (16). Their 59 occurrences constitute 76.6% of gains. This is a string/count observation; no semantic translation or morphological analysis is needed for the certificate. All gained targets had no candidate under their true bag but gained one after the wrong mapping. A candidate is only an anagram match; it need not be the original word.

The estimation partition also contains 8 both-hit changed bags, 1,793 both-hit unchanged bags, 243 neither-hit changed bags and 845 neither-hit unchanged bags. These six disjoint categories sum to 3,000. Exact-word correctness falls from 1,423 to 1,402 despite the hit increase. All decompositions and ranked type counts.

## Neighborhoods of the true key

Every single pair swap was evaluated, without choosing keys from evaluation outcomes. The table reports the estimation neighborhood.

| View | Single swaps | Better than truth | Tied | Worse | Largest hit difference |
|---|---:|---:|---:|---:|---:|
|Arabic|666|2|0|664|+2|
|English|325|0|3|322|0|
|Hebrew|351|3|0|348|+41|
|Latin|253|0|0|253|-9|

The Hebrew swap ט / צ gains 41 estimation hits by itself, nearly accounting for the selected cycle's net gain. The other improving Hebrew swaps gain 12 and 3. All three lose matches on both evaluation intervals. Arabic's two improving estimation swaps gain only 2 and 1, and also lose on both evaluation intervals. Therefore, even perfect search of this neighborhood need not prefer the true key on the estimation passage.

Latin's true key is the unique best mapping within the one-swap neighborhood at all three stages. Arabic and Hebrew also become unique neighborhood maxima on both evaluation intervals. These are local statements; no global optimum was established.

English estimation ties occur for j/q, j/x and q/x. They change 1, 5 and 6 estimation occurrences respectively, so they are not structurally identical count columns. Some different rare-symbol swaps also tie on the evaluation intervals. The scoring resolution, not complete symbol absence alone, creates ambiguity. All 1,595 neighbors.

## Diagnostic paths and limits

We recorded 89 states along deterministic paths from true keys to the eight selected keys. Each path swaps the required target into the first differing cipher position. These use knowledge of the true alphabet and are never supplied to the optimizer. They are exact explanations of score changes, not decoding algorithms. Paths; mapping cycles.

The earlier E065 pooled result is preserved: its correct key was a unique one-swap maximum on different, longer pooled queries. E073 establishes that this property does not hold uniformly across the separately selected E071 estimation passages. Query composition, coverage and sample size matter. A repeated-word mechanism is measured here; a broader historical or linguistic explanation remains untested.

## Next step

[E074 design](../experiments/E074_design_brief.md) proposes one transparent change: score distinct encrypted bag types equally, limiting repeated-form influence. First compare this score on the fixed candidate keys and complete true-key neighborhoods; do not run another search or open another interval until the score's behavior is understood. These are adaptive diagnostics, not fresh confirmation. Final-form constraints remain a separate possible study, with their assumptions requiring explicit known-language controls.

## Verification

Eight scientific tests pass. Independent integer-count-vector code checks all 24 decompositions, 13,656 changed-occurrence records, 4,785 staged neighbor scores, 3,726,265 count-vector comparisons and 89 path states. All 2,945 prior hashes remain intact. Production uses sorted strings; verification uses swapped integer counts. The analysis took 18.52 seconds and used no native data, GPU or Azure. [Validation](../results/E073/v1/validation.json).
