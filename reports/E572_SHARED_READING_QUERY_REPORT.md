# E572 — Possible words are not automatically a possible message

All 44,805 registered source-free queries agree with independent enumeration of the full rule space. This includes 9,216 marginal word queries, 34,048 occurrence-reading vectors, 1,536 base-feasibility queries and five fixed extension demonstrations. There are 6,489 positive witnesses, 38,316 complete negatives and no censored matrix queries. These are constructed logical controls, not manuscript statistics.

The most useful result is the 1,872 candidate vectors whose individual words are possible but whose combined reading is impossible under a shared rule. Reporting marginal word lists alone would invent these messages. The exact query imposes every chosen word equation together with the same partial codebook, including bindings outside those words. Positive extensions retain all unused-entry completions; complete negative answers require both complete family coverage and complete local search.

The fixed extension example also passes. A family that already maps `a` to `0` and `c` to `1` can acquire `b` to `01`. Therefore `01` can read `b`, although the family's certain witness was `ac`. When `01` occurs twice, all four combinations of `b` and `ac` are possible under that single completed rule. This is uncertainty, not four independent codebooks or four certified translations.

Thirty-six scientific fixtures pass, including shared-key contradictions, injectivity, opaque relabeling, missing-word and unsound-family refusals, positive capped witnesses and negative censoring. An early positive witness proves existence even when search did not enumerate all alternatives. If no witness is found after a cap, the answer remains UNKNOWN_CENSORED. The query engine checks family soundness and domain consistency; it inherits completeness from the hash-bound audited producer. It cannot certify completeness of an arbitrary family list.

The independent audit imports no production family or equation solver. It enumerates all 120 full assignments in each of the 1,536 cases, derives exact lexical images, checks every candidate vector and each positive witness's full completions, and verifies the fixed examples. Producer and audit finished under clean storage guards in about seven and five seconds. Inputs and outputs were frozen before their dependent actions. No native/natural text, image, language prior, GPU, Azure, publication or reset was used.

## Plain-language explanation

**Question.** If several words look individually plausible, can we put them together as a reading?

**Approach.** We tested each proposed combination while requiring every word to obey the same writing rule. A separate exhaustive method checked the answers.

**Findings.** Almost two thousand combinations in the artificial tests were individually plausible but inconsistent together. The method detects this, and it also finds alternatives that a convenient example word would miss.

**Limitations.** The alphabets and word lists are supplied. This verifies a tool for managing uncertainty; it does not recover Voynich meanings or establish its writing units.

**Next step.** Test the method on a mechanically selected portion of already exposed known training text, encoded with variable character lengths and hidden boundaries. Preserve all compatible rules and reading alternatives.
