_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E301: historical training-source exact evidence resources

Independent arithmetic/retention audit PASS; 2/4 registered resource gates PASS. 4/12 cases complete, 0 state-limited, 6 time-limited and2 memory-limited. Full readiness **FAIL**. This is a supplied known-language development source, not native Voynich decoding. [Protocol](../experiments/E301_historical_open_resource_protocol.md); [validation](../results/E301/v1/validation.json).

## Fixed source, cases and limits

One historical training fold preserves130 Unicode codepoints/12,675 training word types, the exact E269 order-two positive-EOS counts and smoothing, 30 supplied emitted units and10 proposed TOP1 rules. Rules include false alternatives; none are removed by answers. Background-only and fixed uniform-rule channels each score four evidence-only observations and two full-moment observations. Inputs are empty, the shortest supplied marker, its double, and one actual training raw word selected by frozen hash. Query length is0/1/2/6; target/native/validation/test text is absent.


| Case | Channel | Query | Full moments | Outcome | Constructor seconds | Total seconds |
|---|---|---|---|---|---|---|
| 0 | BACKGROUND_ONLY | EMPTY | False | COMPLETE | 27.909 | 27.910 |
| 1 | BACKGROUND_ONLY | SHORTEST_MARKER | False | TIME_LIMIT | 27.836 | 120.013 |
| 2 | BACKGROUND_ONLY | DOUBLE_SHORTEST_MARKER | False | TIME_LIMIT | 27.972 | 120.016 |
| 3 | BACKGROUND_ONLY | FIRST_ACTUAL_TRAIN_RAW_BY_SHA | False | TIME_LIMIT | 27.867 | 120.010 |
| 4 | BACKGROUND_ONLY | EMPTY | True | COMPLETE | 27.917 | 27.920 |
| 5 | BACKGROUND_ONLY | SHORTEST_MARKER | True | MEMORY_LIMIT | 28.716 | 34.115 |
| 6 | FROZEN_TOP1_UNIFORM | EMPTY | False | COMPLETE | 28.595 | 28.596 |
| 7 | FROZEN_TOP1_UNIFORM | SHORTEST_MARKER | False | TIME_LIMIT | 28.847 | 120.018 |
| 8 | FROZEN_TOP1_UNIFORM | DOUBLE_SHORTEST_MARKER | False | TIME_LIMIT | 28.441 | 120.015 |
| 9 | FROZEN_TOP1_UNIFORM | FIRST_ACTUAL_TRAIN_RAW_BY_SHA | False | TIME_LIMIT | 26.947 | 120.013 |
| 10 | FROZEN_TOP1_UNIFORM | EMPTY | True | COMPLETE | 28.376 | 28.378 |
| 11 | FROZEN_TOP1_UNIFORM | SHORTEST_MARKER | True | MEMORY_LIMIT | 27.288 | 32.600 |


## What was independently checked

Before historical scoring, the fixed-word forward reference was qualified on10,540 exact conditional probabilities against explicit labelled paths. The auditor reconstructs historical source/context counts from training words and checks exact immutable E269 equality, source EOS lower bound, completed empty evidence, finite length normalization, operational limits and completed full-moment action/length conservation. For completed cases it separately sums10 or fewer frozen original-word terms and checks this nonnegative partial mass is no greater than complete evidence. This is a lower-bound diagnostic, not dictionary conditioning, a word mode or exhaustive verification of the large historical sum.

4 fixed-word source terms, 4 completed-case partial bounds, 4 exact empty probabilities and2 moment conservations are checked. Large complete open sums depend on the previously qualified unchanged E295/E297 kernels; they are not separately exhaustively enumerated here. 34,729 earlier hashes remain intact. All failures and original scopes are retained.

Registered resource gates:

- all12_classified_four_empty_complete_reference10540_pass: **PASS**.
- all8_evidence_complete_positive_within_limits: **FAIL**.
- all4_full_moments_complete_conserve: **FAIL**.
- completed_empty_source_partial_checks_and_resources: **PASS**.

## Decision and limits

Do not begin a broad historical fit from these resource results. The wide source requires2,231,061 dense context/token entries, and nonuniform exact rational additions can remain expensive after construction. E302 separately counts exact shared rows without changing running E301 inputs. A compact implementation must receive its own mathematical qualification and matched resource study; construction savings cannot guarantee inference completion. Any precision change or larger state budgets need separate registration and retained earlier failures.

Language, literal/marker identity, source information and original word counts are supplied in this exposed historical control. Positive evidence or a resource pass would establish neither a language detector nor native semantics. Exact most-probable original-word search, unknown mapping/source/rule identification and independent semantic validation remain unresolved.

## Plain-language explanation

**Question.** Can the method that worked on artificial examples handle a real historical training source within practical limits?

**Approach.** Run a few fixed examples with strict time and memory checks, including empty-input controls and checks against independently calculated probability terms.

**Findings.** 4 of12 cases complete; 6 hit the time limit, 0 hit a state limit and2 hit a memory limit. Full readiness isnot passed.

**Limitations.** An unfinished calculation is not evidence that a spelling is impossible. This source's language and symbols are already supplied, so even successful calculation would not decipher Voynich.

**Next step.** Qualify exact sharing of duplicate source rows, then measure whether it improves these same fixed cases. Preserve all rare characters and earlier failures.
