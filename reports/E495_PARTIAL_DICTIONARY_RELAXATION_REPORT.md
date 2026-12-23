# E495 — Necessary partial-key dictionary gate passes finite qualification

The new gate asks whether any word in a fixed dictionary could match an encoded word after assigned units consume their exact strings. Unassigned occurrences independently consume nonempty strings within the declared length bound. Repeated unknown-unit consistency and injectivity of their eventual values are deliberately relaxed. A negative rules out that partial key under this dictionary/model; a positive does not supply a consistent full key, reading or meaning.

P1/P2 finite soundness passes: 551 partial-key cases, 471 complete relaxed negatives and 80 relaxed positives. Independent 57,582 full injective-codebook checks and a separate regular-expression implementation agree with the entire relaxed language. All consistent finite completions survive; every negative has no such completion. P3 21 of the ordinary positives have no consistent injective completion; two deliberately constructed false positives also remain positive. These are engineered cases, not a false-positive rate for natural text or Voynich.

Twelve scientific fixtures pass, including repeated unknowns, value collisions, fully bound words, literal Unicode and cache-disabled/eviction equivalence. Derived substring/length/prefix/suffix indexes only narrow candidates by necessary properties. The bounded cache changes performance, not semantics. Literal dictionary words and unit IDs remain untouched. Outputs frozen before independent regex/codebook audit; shared literal-string operations disclosed.

Producer/audit guards2.93/2.96seconds, no physical disk errors. No natural/native/protected text, images, model changes or cloud resources. E494 continues with its original algorithm and bounds; this separate qualification does not revise that running test. Next apply the gate to known actual partial keys and every retained alternative from earlier known-text searches, checking complete source word sets without supplied word-by-word meanings. Only complete negatives may become forward-pruning decisions.

## Plain-language explanation

**Question.** Can we reject a bad partial key before every symbol has a value?

**Approach.** We check whether any dictionary word could still fit, giving the unassigned symbols extra freedom. Small examples let us inspect every real completion independently.

**Findings.** Impossible cases are safely rejected. Some cases that pass are still impossible once stricter shared-key rules are enforced, as expected.

**Limitations.** Passing is only permission to keep searching, not a decoded word. A rejection is conditional on the chosen dictionary and encoding model.

**Next step.** Test the gate on known text and prior false partial keys before integrating it into the main search.
