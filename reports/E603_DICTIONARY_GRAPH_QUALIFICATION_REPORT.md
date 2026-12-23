_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E603 — Exact dictionary graphs preserve every tested word and encoding

14 October 2026, America/Chicago; 15 October UTC. Constructed data only. Registered inputs and outcomes frozen before independent audit.

## Plain-language explanation

**Question.** Can a smaller dictionary representation preserve exactly the same word choices for a second decipherment test?

**Approach.** We represented words as paths through a graph, sharing identical endings rather than storing them repeatedly. We compared its answers with direct lists of words and their encodings. The tests include repeated letters, words that share beginnings, different words with the same encoded output and unused letters.

**Finding.** All 3,901,440 small checks and 5,000 larger checks agree, with no unfinished answers. For the larger synthetic dictionary, sharing reduced 11,913 prefix-tree nodes to 7,253 graph states while retaining exactly the same 2,000 words. Twelve targeted software tests also pass.

**Significance.** This gives the next solver a verified way to reuse dictionary structure. It may avoid the repeated whole-word alternatives that made earlier native searches expensive. It has not yet been used here to discover unknown letter values.

**Limits.** These are correctness and representation results on invented data, not new manuscript readings. Finding one matching word is not proof of a unique reading. With an incomplete key, failing to find a fully specified word does not rule out future letter assignments.

**Next step.** Build and qualify a second symbolic formulation using these exact graphs, then compare it with the native results. Preserve the existing dictionary, encoding assumptions and source uncertainty.

## Qualification scope

Every subset of eight supplied unit words, including the empty dictionary, is combined with all 120 injective three-unit binary length-one/two keys. Every binary raw string of length zero through six is queried: 256 × 120 × 127 = 3,901,440 questions. Packed blocks preserve all positive, negative and censored positions explicitly.

| Matrix | Questions | Matching | Nonmatching | Censored |
|---|---:|---:|---:|---:|
| Complete small matrix | 3,901,440 | 119,040 | 3,782,400 | 0 |
| Synthetic 2,000-word scale matrix | 5,000 | 2,000 | 3,000 | 0 |

The scale dictionary uses the frozen generator and 32 unit symbols. Its known key assigns distinct five-bit strings. Queries include every true encoding, a first-bit change for each and 1,000 strings whose lengths cannot be multiples of five. Expected answers come from explicit word encodings; no assumption forces a bit-flipped word to be negative. Both source words and exact queries were frozen before matching.

The graph merges only identical labeled residual word languages; missing edges reject implicitly. Input duplicate counts are explicit, and original source spellings/witnesses remain outside this representation unchanged. The matcher reports membership using currently bound units and one witness, never exhaustive reading domains or uniqueness. Resource-censored compilation returns no partial graph; capped matching returns unknown, not negative.

## Independent evidence and retention

The auditor imports neither graph compiler nor matcher. For all 257 compiled dictionaries, it enumerates the complete accepted unit-word language and compares it with the exact input set. It checks acyclicity, reachability, state interning, prefix-node counts and minimum/maximum suffix lengths. Every packed membership bit matches direct encoding, and every returned witness is an actual input word producing the queried raw string. P1–P5 pass.


Artifacts: [protocol](../experiments/E603_FINITE_DICTIONARY_GRAPH_QUALIFICATION_PROTOCOL.md), [exactness note](../research/notes/E603_FINITE_DICTIONARY_GRAPH_PROOF.md), small graphs, scale graph, [summary](../results/E603/v1/summary.json), independent audit. No unknown-key solver, language identification or translation is established by this stage.
