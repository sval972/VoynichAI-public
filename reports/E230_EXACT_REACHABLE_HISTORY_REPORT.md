# E230 — Exact parsing with only reachable context histories

2026-10-04. Six equivalence/topology gates **{'all_short_dense_fields_exact': True, 'all_long_dense_fields_exact': True, 'all_source_fields_truthmetrics_exact': True, 'independent_reachable_topology_exact': True, 'no_possible_state_pruned': True, 'strict_reduction_and_fixtures': True}**; joint **True**.

## Question and method

The dense E227graph evaluates every possible previous-letter history at every glyph position, including histories no cipher prefix can produce. Propagate ALLhistories reachable under positive component/channel edges from the initialemptyhistory, then perform the same exact backward dynamic program on those states. No beam, threshold, greedy split, floating-score approximation or legal-state pruning. Exact context-factor caching and selected-stream mass retain the prior semantics; maximum singlepath still differs from maximum combinedplaintextmass.

## Results and verification

All51fixtures pass. Every graphfield exactly reproduces **7,752E227short cases**, **12E227long cases** and **64E228actual-cipher outputs**. All64truth masses, independently recomputed editdistances and exact-message flags agree. A separate literal-catalog prefix enumerator checks every reachable-history set onshortcases; literal-catalog history propagation checks long/sourcecases without importing productiongraphs or edges. Long independent lexicalextrema remain unqualified as in E227; output equivalence doesnot add a new fulllexoracle.

For64sourceoutputs there are **25,458reachable states** versus **17,441,620dense states**, a fraction **0.145961%**. ALL64sourcecases strictlyreduce states; **7728** nonemptyshortcases also strictlyreduce. Exact sourcefactorcache entries **19,490**. This is a property of these fixedciphercases, not a universal bound or semantic result.

Primary computation takes **12.13s** for the combinedshort/long/source workload; guard primary **14.55s**, audit **132.18s**. Timings are descriptive, not a controlled hardware speedup study. No physical storage events; prior sealed hashes unchanged. Existing cipher/source/model/normalization/roles/results remain unchanged, including E228Latinregression/jointFAIL.

## Limits and next step

Optimization qualifies exact computational equivalence only. It doesnot improve the scientific score, add a historicalkey/family, solve unknown-key search or decipher Voynich. SamealreadyexposedFIT/source outputs only, no new corpus/native/CAL/FINAL/GPU/Azure/reset/download/publication/contact. Next qualify fixed-topology key-dependent compilation, then register actualunknown-key-and-grouping known-answer recovery with explicitbudget/falsepositiveconditions.

## Plain-language explanation

**Question.** Can we make the calculator faster without dropping any possible reading?

**Approach.** We calculate only letter histories that the cipher marks can actually produce, then check the results against the slower calculator.

**Findings.** Every checked result is identical. The practice ciphercases use about0.146%of the slower calculator's context states.

**Limitations.** Faster calculation gives us the same answers, including wrong ones. It doesnot make the scoring rules historically correct.

**Next step.** Use the exact calculation to make simultaneous key/grouping searches practical and test them on known practice texts.

[Protocol](../experiments/E230_sparse_history_graph_protocol_v1.md), [summary](../results/E230/v1/summary.json), [audit](../results/E230/v1/validation.json).
