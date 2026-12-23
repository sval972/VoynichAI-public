# E388 — Exact counts for a supplied diagnostic spelling

C1 and C2 PASS. The [registered](../experiments/E388_EXACT_TARGET_SEQUENCE_COUNT_PROTOCOL.md) product-state counter was qualified on all63,145 E386 synthetic graphs and all31 ordered a/b identity lists of lengths0–4: **1,957,495** graph/target counts. Every count matches independent equality comparisons over the previously qualified complete route lists. All per-graph target sums equal the exact total number of routes. There are177,603 nonzero counts; this is a property of the enumerated synthetic families, not a manuscript detection rate.

All10 fixtures pass, including blank/null edges, repeated labels, literal multi-character identity atomicity, same-word different-partition alternatives, invalid inputs and a100step graph with2^100 total routes but exactlyone all-a route. Production counting uses exact integer states and does not use the known route list to compute its answer. The auditor imports no production counter and uses explicit complete route emissions. [Full validation](../results/E388/v1/independent_validation.json).

All31 counts for every graph and the frozen target list are retained. Producer PID12296 exited0 in43.925 guarded seconds; auditor PID7328 exited0 in4.929 guarded seconds; guards clean. Ten fixtures, checkpoints and <50MiB output cap passed. No images, corpus, dictionaries, network, model training, GPU or Azure. E387's image reader/settings and acceptance rule are unchanged.

## Meaning and limits

This is an exact diagnostic counter on a fully specified forward graph. It can count routes emitting a supplied control truth without enumerating every route. It cannot choose an unknown reading: the target is given to the diagnostic, not inferred. Multiple counted routes may disagree on ink ownership. Counts and fractions of graph routes are combinatorial quantities, not confidence that a word is correct or meaningful.

Qualification does not establish that an image-to-edge policy covers all plausible physical letters or that its accepted labels correspond to a real alphabet. The next step is a separately registered ambiguity diagnosis of E387's known printed controls after its independent audit finishes. Preserve the strict reader failure if present; do not regrade it using target counts.

## Plain-language explanation

**Question.** Can we count how many possible splits give a particular known spelling without listing every possible split?

**Approach.** Track the position in the image graph together with the position in the supplied spelling, using exact whole-number counts. Compare every answer with a separate method that lists the small test cases' paths.

**Findings.** All1,957,495 counts agreed. This gives us a reliable way to describe ambiguity in known-answer controls.

**Limitations.** The spelling is supplied for the check. The method does not discover an unknown word, and many supporting splits do not make a proposed translation trustworthy.

**Next step.** Measure how alternative partitions differ in the printed sequence controls, keeping the original recognition decisions unchanged.
