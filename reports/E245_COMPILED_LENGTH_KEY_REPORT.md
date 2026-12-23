# E245 — Supplied-length key parsing is exact; local searches still have traps

2026-10-04. All six mathematical qualification gates pass. We can now hold each message's length fixed while searching its label key, without dropping any eligible component path. This source-free qualification establishes arithmetic and search replay, not key recovery on Voynich or inferred text length.

## Architecture and fixed tests

The new parser reuses E231's fixed component topology and key-dependent context factors. It adds emitted-letter length to each state, excludes paths that cannot end at the supplied length, and propagates exact path counts, total mass, best-path weight/tie count and mapped lexical extremes. A relabeling key does not change component length, so this support restriction is independent of the key. Chosen-string mass uses the qualified inverse-target routine; every path matching a fixed string has its length.

Each instance has a fixed copied tuple of per-message lengths. Empty, impossible, unknown-token and full-loss/barrier cases remain explicit. Existing full-swap objective search and monotone conditional alternation dispatch to this evaluator without changing their rules. Neither algorithm gains a global-optimum certificate from this extension.

The frozen universe covers all **2,070** earlier three-label toy instances: 115 stream questions, two context orders, three weight profiles and three boundary rates. Every bounded length vector and all six keys are tested. The upper length bound follows from at most two plaintext letters per nonempty glyph component and includes an impossible upper value. No source text or decoder outcome selects lengths.

## Independent results

- **125 fixtures** in overlapping retained suites pass; these are not 125 newly written tests.
- **21,780 length vectors /130,680 key evaluations**, including all numeric, chosen-string mass and short lexical fields, match literal component-path enumeration. **102,960 positive path checks** are retained in the audit counts.
- All **12,420** key-wise unrestricted count/mass/best aggregates equal old E229 values exactly when length vectors are combined.
- **24,840 full-swap searches and12,420 conditional alternations** at the fixed glyph-count length vector match independent score/context traces exactly.
- **21,780 short identity scale pairs and6 long pairs** obey exact division by23^length per message and23^summed lengths jointly; choices, ratios and ties are unchanged.
- All **36 key evaluations** across six100-glyph synthetic cases have independently checked numeric counts/masses/best weights/tie counts and selected-string masses. Long lexical fields additionally replay through the older qualified length graph; independent full long lexical extrema remain unqualified.

The independent expected short records/traces import neither the new parser nor production search. They reconstruct the literal codebook, channel factors and old weight formulas. Long numerics use a separate substring/barrier length-forward calculation. Internal compiled-state counts are production diagnostics, not a separate independently established performance claim. K23 performance remains unqualified.

## Preserved search failures

Even with a fixed length, full-swap search stops below the global toy optimum in **202 total-mass trials and222 best-path trials**. Conditional alternation has **1,290 global gaps**, including **948 conditional stops with an improving fully reparsed swap**. These counts concern the registered toy universe and fixed starting guesses, not independent manuscript trials.

Thus length control prevents one ambiguity while leaving search traps. A conditional optimum is not a full optimum, and a full local optimum is not a global solution. These negative results remain alongside successful arithmetic qualification.

Guarded primary 47.53s and audit 121.06s, all prior sealed hashes exact and no physical storage events. All artifacts remain in the project. No source/native/CAL/FINAL/public-confirmation text, GPU, Azure, reset, publication or researcher contact entered this experiment.

## Next step and scope

Finish E240's unchanged larger-neighborhood audit and freeze E244's different-sourcegroup known-key benchmark. Then register a supplied-length hidden-key diagnostic, using this qualified kernel and clearly exposing the extra length information. It can distinguish length uncertainty from key-search failures; it cannot supply Voynich's unknown length, alphabet, family or language.

## Plain-language explanation

**Question.** Can we test key finding while keeping the number of decoded letters fixed?

**Approach.** We added an exact length restriction and checked every key and possible reading in many small artificial examples. A separate program also checked the search steps.

**Findings.** The calculations are correct, but searches can still get stuck on wrong keys even when length is supplied.

**Limitations.** These are artificial examples with information we do not have for Voynich. Larger-alphabet speed and a way to infer manuscript length are still missing.

**Next step.** Use this tool in a separately registered key-search diagnosis and test different source passages.

[Protocol](../experiments/E245_compiled_length_key_protocol_v1.md), [summary](../results/E245/v1/summary.json), [independent audit](../results/E245/v1/validation.json).
