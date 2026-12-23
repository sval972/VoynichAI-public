# E493 — Iterative engine handles deep constraints without changing the model

The typed production adapter uses the already frozen E492 explicit-stack engine. Its audit ancestry is disclosed: the twelve known-case regression matches are shared-engine conformance, not a new independent inference algorithm. Original recursive tools and all failed known searches remain intact.

P1 finite qualification passes: twelve toy cases, nine complete/three capped, independently checked against 378 whole codebooks. All twelve E492 known cases reproduce keys, counters and censoring exactly. P2 the synthetic 1,500-word constraint set completes with the sole compound key 0→ab, 1,504 nodes and 1,500 word checks. The original recursive engine raises the expected RecursionError on that same deep setup. Runtime recursion limit remains 1,000, unchanged; this is a stack-depth failure, not a storage fault or a decoding breakthrough.

Unittest discovers 24 fixtures: imported original class, inherited adapter cases and two added depth/input cases. Some inherited methods directly exercise the original recursive function; that shared coverage is retained rather than counted as independent new checks. The finite and stress mathematical audit calls no production search. Outputs frozen before audit; producer body15.74seconds/guard18.99, auditguard2.98seconds, no physical disk errors.

No new natural text, native/protected data, images, cloud or model training. Next separately test a complete fixed known word set under the same literal unit-string model. More constraints may reject arbitrary early keys, but recovery, uniqueness and improved speed have not yet been demonstrated on such a test.

## Plain-language explanation

**Question.** Can the search handle many word constraints without crashing because its functions call themselves too deeply?

**Approach.** We used an explicit task stack and checked small exhaustive cases, old results and a deliberately long artificial example.

**Findings.** The iterative version handles the long example; the old recursive version reaches Python's depth limit. Small-case answers and old results remain identical.

**Limitations.** This improves reliability, not understanding of Voynich. Larger real constraint sets still need testing.

**Next step.** Use all words from one fixed known source to test whether added evidence helps recover its key.
