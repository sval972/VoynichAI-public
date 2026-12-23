# E710 — Qualified metrics and non-equivalent acceptance rules

## Main result

Ten selected definitions from LR092's pinned source were executed only on artificial inputs in a controlled harness. All 20 fixtures and 5,152 registered grid questions pass independent checks. No external module, CLI, generator, manuscript corpus or native calibration cache was imported or run. Parser/cache I/O used in-memory fixtures only. Missing dependencies were not installed or silently repaired.

The numerical behavior and the acceptance rules are separate findings:

|Component|Registered questions|Verified behavior|
|---|---:|---|
|Tokenization|512|Matches exhaustive partition-based longest-match oracle; 504 cases contain undeclared single-codepoint fallbacks.|
|Boundary metrics|512|MI, end-to-start percentages and bilateral counts match independent counting/entropy calculations.|
|Shape classifier|1,728|Independent OLS/CV agrees on nonconstant frequencies; 12 constant-frequency cases retain undefined/conventional R² separately.|
|Acceptance paths|2,400|Each path matches its own rational-rule oracle, while their component verdicts differ on 1,440 summaries and whole verdicts on 234.|

The abstract acceptance grid has 288 all-pass summaries under the main profile and 162 under the separate verifier. The MI component differs in 480 cases and bilateral component in 1,200; shape/end-start rules agree on this grid. These are deliberately constructed input combinations, not natural error rates. Some summaries have not been shown to co-occur in any actual corpus. The differences are operational definitions, not evidence that the paper's historical result tables are false.

## Why the paths differ

The main profile imposes only an MI lower bound; the separate verifier also imposes an upper bound. Their bilateral conditions use chunk fractions versus a full-corpus reference match. Both admit an Intermediate shape under a non-plateau reference. A stricter-looking qualitative display does not replace that joint acceptance rule.

This resolves which behavior the pinned functions have under known inputs. It does not resolve which historical code edition generated the preprint, supply the missing older module, or reproduce a published native result. We should not mix acceptance statements across these paths or treat a binary structural pass as evidence of meaning.

## Input and cache fixtures

The tokenizer preserves text by falling back to raw single codepoints outside its declared inventory. That behavior is useful to know, but it is not strict inventory validation. The fictionally tagged parser examples remove uncertainty punctuation and discard single-character strings; original notation cannot be silently fed through that view as if uncertainty were retained.

The synthetic calibration cache is returned for changed requested source names/chunk/shuffle settings without opening those requested sources. This verifies the cache-hit behavior of the selected functions. It does not estimate how often a user actually encounters a stale cache. Our source/version bindings remain mandatory.

All source definitions were hash-selected and frozen before compilation; module top-level code and native reference constants were not imported. The harness is narrow and is not claimed to be a general security sandbox. Calls to file access from the selected parser/cache definitions were routed to recorded in-memory stubs, with fresh calibration forbidden. Independent auditing checks the exact definitions, all saved inputs/outputs, seeded grids and fixture traces.

## Verification and limits

Maximum MI disagreement is 4.22×10^-15 bits; nonconstant shape R² disagreement is 3.34×10^-15 and CV disagreement 2.23×10^-16. No near-threshold shape case occurred. Frozen tolerances remain unchanged. The 12 constant-frequency R² values are retained without a false exact-regression interpretation.

The run used installed Python 3.13.15 and NumPy 2.3.2, one CPU thread, and about 1.72 MB raw JSONL. Producer body time was about one second; timings are local descriptions. All guards report no physical storage events. No network during execution, native/protected input, image, GPU/Azure, publication, contact or reset. The fixed grid is CLOSED.

Next investigate a precise manuscript mechanism question: which boundary measurements exceed what is expected from the same fixed word inventory under within-line permutations? First check that this is distinct from earlier closed tests, qualify exact null moments on artificial cases, then register a separate training-only source-bound analysis if warranted. Use project-preserving tokenization and uncertainty policies rather than adopting the external CLI. No automatic protected evaluation or new decipherment claim follows.

## Plain-language explanation

**Question.** Do this benchmark's different checking programs make the same decision?

**Approach.** I ran only the selected functions on small artificial inputs and checked every result with separate calculations.

**Findings.** Basic measurements agree, but the checking paths can apply different pass/fail rules. Some parsing and cache behavior also needs explicit handling.

**Limitations.** These are controlled tests of functions, not a reproduction of the paper's Voynich findings or evidence that a script has been read.

**Next step.** Ask which manuscript patterns require genuine word-order dependence after accounting for the words already present.
