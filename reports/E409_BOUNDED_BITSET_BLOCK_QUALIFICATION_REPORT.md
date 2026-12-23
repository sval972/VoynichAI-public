# E409 — Exact bitset joins and explicit work limits qualified

B1–B5 PASS. All17,199 finite outputs reproduce the original E406 result dictionary exactly, including candidate order, keys, literal outputs, segmentations and search-node counts. Independent forward-key truth agrees. All160 cap-control outputs replay and remain subsets of complete truth. Censor counts:root32, compatibility work5, node18, solution5, time32. Every censored run refuses unique/no-match certification; root/work counters stay within literal limits. Seven scientific fixtures pass, including lazy composition order, compound-key equality, malformed limits and complete root callback retention.

The family is unchanged: literal groups of length up to3, injective codepoint values, globally prefix-free used units and fixed whole-word boundaries. Bitsets filter incompatible partial keys rather than repeatedly scanning every candidate. Composition generation is streamed; full root domains can be serialized by a callback before global search. Explicit compatibility-intersection and root-visit budgets supplement node/solution/time budgets. Time is checked cooperatively at safe points, not a certified hard deadline; allocation, prefix-cache lookup or serialization costs are not all counted as intersections. This qualification does not guarantee long-query speed or memory bounds. Actual resource accounting is retained per case; elapsed seconds are measured, not exactly replayed.

Complete answers are byte-bound to the unchanged E406 full ledger rather than duplicated; new resource records and all160 capped full outputs are retained. Auditor independently forward-enumerates finite keys and replays exact output dictionaries/counters. Full search-node state traces are not independently replayed. Producer2.50s; guards4.99/4.96s, physical events clean. No comparative/native values, long-source fitting, GPU, downloads or Azure. E407's unfinished search and56.65second overrun remain unchanged; an improved implementation is a separate qualified result, not a rescue of that outcome.

## Plain-language explanation

**Question.** Can we make the search cheaper and stop it safely without changing its answers?

**Approach.** We filter compatible candidates in batches, stream possible groups instead of building all of them at once, and add limits inside the search. We compare complete results with the earlier solver and independent known truth.

**Findings.** Every tested complete answer stayed exactly the same. Budget-limited searches returned valid partial answers and correctly avoided claiming that an answer was unique or missing.

**Limitations.** Small tests cannot guarantee that realistic searches will be fast. A timed-out search can still miss a correct answer, and cooperative stopping can take slightly longer than its budget.

**Next step.** Separately rerun the unchanged known-source cases with root-data checkpointing and prospective resource limits before applying the family to the fixed Voynich words.
