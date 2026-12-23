_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E387 — A correct spelling does not establish unique ink boundaries

The strict known-print sequence reader fails its primary coverage gate. R1/R2/R4/R5 PASS; **R3 FAIL**. All69primary known source partitions are retained, but only34 have one accepted route. The remaining35 have multiple accepted partitions emitting the same spelling. No thresholds, boundaries, gaps, expected word lengths or acceptance rule were tuned after this outcome. [Registered protocol](../experiments/E387_PRINTED_SEQUENCE_CONTROL_PROTOCOL.md); [registration](../data/metadata/E387_preregistration.json).

## Design and observations

The public deterministic constructor combined supplied all-owned printed letters into69families:23singles,23same-letter pairs with four empty columns,23cyclic-next-letter pairs with adjacent bounding boxes. Adjacent boxes need not mean touching ink. All source pixels, including noise, were translated without scaling or cleaning. The three cutoffs give207controls; reference130/grid32 remain fixed. The expected spelling is not passed to the interval reader or graph solver.

Every interval with occupied first/last columns was scored against all23identities; blank columns get explicit blank steps. The unchanged local4/5Jaccard and1/10margin gates build the graph. Strict acceptance requires exactlyone nonblank complete route. Results:

| Query cutoff | Known truth partition retained /69 | Correct strictly accepted | Wrong accepted | No path | Partition ambiguity |
|---|---:|---:|---:|---:|---:|
|100diagnostic|61|31|0|8|30|
|130primary|69|34|0|0|35|
|160diagnostic|69|35|0|0|34|

Primary strict acceptances by family: singles23/23, gap4repeats11/23, adjacent-box pairs0/23. The requirement was at least63/69correct and zero wrong, so34/69FAIL remains. This is a constructed related-source control, not a blind handwriting sample or manuscript accuracy estimate.

All original graphs are complete, with at mostfive routes percase and380routes across207positives. The primary set contains133routes. Its supported spellings equal source truth; identical spelling through multiple partitions does **not** satisfy the registered strict boundary gate. One blank and all23alias controls refuse;69cyclic wrong-key controls recover zero accepted original sequences. The key identities were supplied, not discovered.

## Independent verification and retention

Thirty-six fixtures pass, including all4096small masks at grids3/5 and64small graphs at three caps. The independent implementation imports no production image reader or graph solver. It replays construction/source memberships,393,863intervals including aliases,194,711base normalized patterns and4,478,353rational base score entries; it uses grid-cell/source-row overlap and forward route counts with heap enumeration. Full alternatives, graph routes, failed cases and controls remain in [results](../results/E387/v1/independent_validation.json). This checks the finite engineering policy, not independent paleographic truth.

Constructor PID14900 exited0 in4.972guarded seconds. Producer PID17252 exited0 in710.381guarded seconds; auditor PID10396 exited0 in420.114guarded seconds. All storage guards clean. No downloads, source-image views, native/protected text, GPU or Azure were used.

## Resource deviation



## Inference and next decision

The mask/scoring policy supplies the correct known spelling in the primary constructed controls, but does not establish unique raw-ink ownership. This distinguishes spelling support from physical partition certification. It does not supply a handwritten reading, a Voynich alphabet or a language. The original strict gate and operational deviation stay preserved.

Next E389 will diagnose the actual pixels that alternative routes reassign and whether the unchanged shape scores distinguish those routes. Its supplied target is control truth for diagnosis, never a word prior or a new acceptance criterion. Do not launch handwriting/native decoding as if this stronger boundary gate passed.

## Plain-language explanation

**Question.** Can the image reader find letter boundaries in short strings without being told the answer or letter count?

**Approach.** Combine known printed shapes into single letters and pairs, then check every possible interval using the same recognition rules. A separate algorithm checked the source pixels and every score.

**Findings.** The correct splits were available in all69primary examples. But only34had a single accepted split. In35cases several splits gave the same letters, so our strict rule refused them. There were no wrong accepted spellings. We also used somewhat more memory than originally estimated and recorded that openly.

**Limitations.** These are constructed images from a supplied alphabet, not real handwriting or Voynich. A supported spelling does not prove exact letter boundaries or a meaningful translation.

**Next step.** Measure which ink pieces move between letters in the alternative splits, and check whether the existing scores distinguish them. Keep the failed boundary test unchanged.
