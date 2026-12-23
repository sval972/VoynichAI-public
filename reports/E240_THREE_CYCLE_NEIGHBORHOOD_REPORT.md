_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E240 — Three-assignment moves on a documented legacy-score search trap

2026-10-04. Full mathematical/pruning audit passes. The registered English three-cycle objective-escape prediction **PASS**. This measures one larger neighborhood under the original E233 score, not global search, normalized-score success or manuscript decryption.

## Fixed question and experiment

E233 documented a badly wrong English endpoint with no improving fully reparsed single swap, despite a higher-scoring true key. We retained the first matching natural3%loss endpoint for Latin and English, with original books, four cipher streams, keys and **unnormalized E233 weights**. Every single swap and both orientations of every three-role cycle is tested:253swaps+3,542cycles=3,795neighbors per case.

We unset the two or three changed key assignments, compute E239's safe partial-key upper score bound, and skip full primary scoring only when the bound cannot exceed the frozen baseline. The independent audit reparses every candidate, including skipped ones. It verifies every two/six compatible whole-key completion at every move. The selected neighbor is the largest strict improvement, ties by complete key then move order. There is no repeated climb or outcome-selected new starting key.

## Results and ground-truth checks

Each source uses the same four repeatedly exposed120-character messages; key ground truth and reading accuracy are examined only after objective selection. Exact-message counts have denominator4 and edits have denominator480.

| Profile | Improving / equal swaps | Improving three-cycles | Primary moves safely pruned | Old → new edits /480 | Old → new exact messages | Old → new observed-key agreement |
|---|---:|---:|---:|---:|---:|---:|
| LA | 0 / 1 | 0 | 1 | 4 → 4 | 3 → 3 | 100.00% → 100.00% |
| EN | 0 / 3 | 2 | 0 | 327 → 256 | 0 → 0 | 25.00% → 35.00% |

All253single swaps independently reproduce the earlier stops:zero improvements for both cases, Latinone/Englishthreeequal neighbors. Any larger-neighborhood score improvement does not imply a correct key or reading. All selected texts/keys and adverse changes are retained in the case summaries. Because the score is the original unnormalized objective, this result cannot be transferred to E236's normalized search without a separately registered test.

## Resource-only continuation and verification

The original primary hit its clean20minresourcecap after5,971of7,590moves. Its returncode2, completed chunks, partial progress, code, protocol and guard were retained. A prospectively committed resource-only v2 amendment extended time toonehour, without changing source, hypothesis, score, move order, pruning, tie policy or gates. A snapshot preserves all **56 old files** byte-for-byte before and after continuation and audit. The remaining1,619moves finished in 387.91s. No physical disk failure occurred.

All **95fixtures**, **7,592 independently reparsed baseline/neighbor keys**, **30,368message parses** and **43,516compatible-completion bound checks** pass. Expected full scores use independently renamed books and the older qualified sparse graph, rather than the compiled primary evaluator. Exact bound construction replays the shared qualified E239kernel; this is not a new independent proof of every large factor table. Large lexical fields are shared qualified graph replay, not independent full large lexical extrema.


## Next step

Complete the separate supplied-length hidden-key diagnosis and freeze the broader known-key benchmark on E243's different sourcegroups. Objective traps, wrong-length readings and uncalibrated source selection remain different problems. A source-free probability-accounting/refusal branch is proposed separately; no acceptance threshold or source-family claim is retrofitted to these cases.

## Plain-language explanation

**Question.** Can changing three key assignments escape a place where changing two gets stuck?

**Approach.** We checked every such change on two fixed practice cases, and a separate program verified even the moves skipped by the speed-up rule.

**Findings.** The English score-improvement prediction was **pass**. The table reports whether that higher score also improved actual letters and key assignments.

**Limitations.** This is one search step using an older scoring rule on familiar artificial passages. A better score is not automatically a correct reading or a Voynich solution.

**Next step.** Test the current decoder on different passages and finish the test separating known length from key finding.

[Protocol](../experiments/E240_three_cycle_neighborhood_protocol_v1.md), [resource amendment](../experiments/E240_execution_amendment_v2.md), all case results, audit.
