_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E745 — Sound pruning on a fresh hidden-key control

16 October 2026. Complete; fixed case and search limits closed. **SEARCH_INSUFFICIENT.**
No manuscript letter, language, sound, meaning or key has been identified.

## Plain-language explanation

**Question.** Can we rule out impossible letter assignments before searching for
an entire decoding key, and does that make a previously specified search useful?

**Approach.** We took an already exposed training passage in a known language and
replaced its letters with anonymous symbols. The fixed selection rule chose a
40-unit passage with 19 different symbols, from a different source group than
the previous hidden-key control. The program received the correct alphabet,
word inventory and sound-change rules, but the two key searches did not receive
the answer. This is a deliberately favorable test, not a simulation of all the
unknowns in the Voynich manuscript.

**Finding.** Before pruning, each of the 19 symbols could represent any of 52
units: 988 possible symbol-to-unit assignments in total. The filter safely
removed 138, leaving 850. The true key survived every pruning stage, and a valid
word-and-rule path survived the final filter. Both searches nevertheless reached
their 10,000-state limit without finding a complete key. Pruning helped modestly;
it did not solve the search problem.

**Why this matters.** We now have a checked method for eliminating some impossible
choices without guessing which language or reading to favor. We also have a
clear limit: local compatibility and these global one-to-one letter checks are
too weak to make this bounded search recover even a favorable constructed case.
Failure to find an answer within the limit does not show that no answer exists.

**Limitations.** This is one constructed control. Its source annotations include
uncertainty, its vocabulary was supplied from training data, and the filter took
additional computation. The result is neither historical validation nor an equal
total-compute comparison. No Voynich text was newly examined.

**Next step.** Qualify a genuinely different representation of the global
consistency problem, such as Boolean path and key constraints, before attempting
another natural-language control. Do not increase this case's budget, change its
traversal, tune a prior, or substitute an easier passage.

## Registered design and separation of information

The [protocol](../experiments/E745_FRESH_PRUNED_KEY_CONTROL_PROTOCOL.md) was
declared source group were excluded. The first eligible sorted case/block was
case 2, block 0. Eligibility required an existing positive provider analysis,
an exact E734 inverse result, 40–120 units and 12–22 distinct units. No fallback
was used. Eight selector fixtures passed.

alphabet, 2,257 word types, 1,468 explicitly identified rules and fixed caps.
The word inventory is an unordered, transductive training-type oracle. Neither
The independent audit reviewed explicit reads and hash bindings; this is a
code/data-flow claim, not an operating-system security-isolation claim.

The unchanged original solver, supplied with the reference map, recovered
exactly one visible key and **three labelled analyses**, matching the frozen
E734 known-stream result. Three analyses describe grammatical derivations of
the same stream, not three different letter keys. The known output was frozen
and checked before pruning; pruning was frozen before reference containment;
both unknown searches were frozen before reference evaluation.

## Pruning and search results

The E744-qualified backward-viability, occurrence-support and injective-matching
filter reached a fixed point in three passes. Each complete relaxed graph was
checked independently:

| Pass | Backward cells | Reachable states | Labelled edges |
|---|---:|---:|---:|
| 0 | 1435 | 1267 | 505495 |
| 1 | 1435 | 1217 | 448312 |
| 2 | 1435 | 1217 | 448096 |

All 2551 retained/removed pair probes were checked
with an independent residual-network maximum-flow implementation. All 19 true
letter assignments remained in every certified domain. The known successful
six-edge word path survived each graph: 18 path
edges checked across three passes. Domain pairs fell from 988 to 850 (13.97%).
Nonempty fixed-point domains do not certify that a complete key exists.

| Arm | Full root edges | Root children | Expanded states | Stored states | Stored edges | Complete keys found |
|---|---:|---:|---:|---:|---:|---:|
| base | 5256 | 5052 | 4883 | 10000 | 10373 | 0 |
| filtered | 5024 | 4822 | 5151 | 10000 | 10378 | 0 |

Root child counts fell from 5,052 to 4,822 (4.55%); expanded states rose from
4,883 to 5,151. These are search diagnostics, not translation quality or solution
probabilities. Both arms stopped at the state cap. Accepted-key and analysis
counts of zero are **lower bounds**; exact solution counts remain null.

P0 correctness/selection/data-flow audit PASS; P1 reference preservation PASS;
P2 at least one pair removed PASS. P3 any complete filtered key and P4 reference
key recovery were **not achieved within the cap**. Neither family rejection,
uniqueness nor absence of false keys follows. No candidate was ranked or chosen.

Pruning took 42.59 s. Base/filtered phases took
36.95/
47.20 s, including each phase's
compilation and root diagnostic. These wall times are machine-dependent; the
filtered arm additionally depends on the separate pruning phase.

## Independent verification and preservation

An independent flat literal compiler reconstructed all 51,902 transition records
and their digest. A repeat-distance matcher and separate unifier checked every
retained key-search transition, complete-node successor list, unfinished-node
prefix, exact DFS frontier, first-parent link, cap decision and DAG path weight:
**20018 assignment states and
20773 assignment edges**. The known-stream inverse
count was independently recomputed as three. Root diagnostics were re-enumerated
without expanding children. All complete-key witnesses were checked algebraically.

The audit also reconstructed every relaxed backward cell, viable edge, occurrence
support intersection and matching decision. It imported no producer compiler,
matcher, pruner or search helper. This is a second implementation by the same
187.52 s; phase checkpoints and full graphs are retained.

validation/final text and previously protected DCS material remained closed.
E735 and E745 remain closed; no case, cap, vocabulary, rule, prior or traversal
rescue was attempted. Raw sources and previous results remain unchanged.

Primary local evidence: selection,
[evaluation](../results/E745/v1/evaluation.json),
[independent audit](../results/E745/v1/independent_audit.json).
