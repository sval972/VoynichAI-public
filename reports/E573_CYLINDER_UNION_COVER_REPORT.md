# E573 — Complete coverage can be checked without listing unused entries

The independent cylinder-union checker passes all 1,168 tiny inclusion decisions and all 1,536 E571-family/E570-full-key comparisons. A separate literal enumeration verifies every decision, each uncovered full-key witness and 53,216 individual inclusions in the comparisons. No cap was reached. This qualifies a coverage tool; it is not a statistical result about Voynich.

The checker preserves overlapping groups and handles a group covered collectively by several others even when no individual group contains it. Values absent from every tested equality are interchangeable, but they still consume separate slots under injectivity. One available representative per anonymous branch is sufficient under the common-domain assumption. Fourteen scientific fixtures and the source-free proof note cover that distinction, capacity, relabeling, refusal and censoring.

The capacity counterexample is informative: with three units and values `0,1,2`, every injective full assignment uses `0` somewhere, so three corresponding cylinders cover everything. Adding value `3` changes this: the full assignment using `1,2,3` lies outside that union. Treating all unnamed values as one reusable alias would give the wrong answer. The literal counterexample is retained.

All units must share exactly the same unrestricted finite domain. Per-unit restrictions, probabilities, codeword-decoding conditions or grammatical constraints are not included. A capped comparison is UNKNOWN_CENSORED. These limits matter when reusing the tool as an independent audit for a larger model. Producer and audit storage guards closed cleanly in about seven and eleven seconds. No natural/native corpus, image, GPU, Azure, language prior, publication or reset was used.

## Plain-language explanation

**Question.** Can we check that a compact collection preserves every possible rule when listing all complete rules would be too large?

**Approach.** We check the equalities that could change the answer, while keeping track of how many unused values remain. If a rule is missing, the checker returns a complete example.

**Findings.** It agrees with exhaustive checking in the registered controls, including overlapping groups and unused entries.

**Limitations.** This works under explicit finite-domain assumptions. It verifies coverage, not words, languages or meanings.

**Next step.** Use it to audit a small known training-text experiment where characters are encoded by variable numbers of visible marks and their boundaries are hidden.
