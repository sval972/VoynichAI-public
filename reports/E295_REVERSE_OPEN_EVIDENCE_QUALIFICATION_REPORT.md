_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E295: exact evidence beyond a fixed dictionary

Independent numerical audit PASS; 4/4 registered gates PASS. This verifies the probability calculation on artificial controls. It is not a word decoder, historical result or Voynich reading. [Protocol](../experiments/E295_reverse_open_qualification_protocol.md); [validation](../results/E295/v1/validation.json); [preceding matched recovery result](E294_MATCHED_INVENTORY_RECOVERY_REPORT.md).

## Calculation and verification

A supplied positive-EOS order-two source generates originals of any finite length. Every action emits a nonempty observation and consumes at mostB originals, so an observation of lengthm limits compatible originals toBm without supplying the true length. The implementation constructs original spellings backwards using a reversed spelling automaton, suffix length and the first two suffix characters. Source transitions remain the original forward probabilities; the reverse extension factors are potentials, never independently normalized.

Every available rule, including a nonmatching emission, appears in the full writing denominator. Literal, wildcard and rule collisions remain distinct labelled paths. States merge only when future source factors, rule availability, suffix length and observation position agree. Exact rational arithmetic sums probability mass and first-moment numerators. It returns evidence, original-length posterior, expected rule/background/literal choices and opportunity-context counts; it deliberately returns no most-probable original word.

The separately frozen reference enumerates every short original and each complete forward writing path, without importing the reverse automaton, state merging or source-potential code. All692 observation evidences and moment vectors match exactly across two source models and five channel controls. It checks70,048 original probability/path terms, 8,312 labelled writing paths and 6,386 exact moment entries. All254 empty/short/interior/EOS source products match the independently constructed forward source. Positive stopping probabilities, residual tail bounds, action-count conservation and consumed-length conservation pass.

All16 fixtures pass, including overlapping spellings, failure-link outputs, nonmatching denominator alternatives, Unicode/composite emissions, zero support and both resource exceptions. Evidence-only and moment-enabled calculations agree exactly. The derivative identity chosen-rule expectation minus opportunity normalization matches independent central differences in log evidence on 52 supported score cases, maximum absolute error6.75e-11 with fixed tolerance1e-6; 18 unsupported score cases remain unscored. Finite differences are approximate; principal evidence/moment equalities are exact.

## Registered predictions and measured resources

- all692_exact_evidence_and_moment_comparisons_complete: **PASS**.
- source_boundaries_tail_and_action_conservation: **PASS**.
- evidence_only_equality_and_supported_scores_within_1e_minus6: **PASS**.
- operational_within_300seconds_1GiB_and_state_caps: **PASS**.

Producer2.107s, peak26.5MiB, maximum41 action states and132 growth states. Independent audit44.778s includes old-artifact checks. Closed guarded wall times4.932s producer and45.952s audit. 34,485 prior unique hashes remain intact. No storage event is recorded. Exact inputs, outputs, full moments, unsupported cases and code/runtime bindings are retained. Local CPU only; no historical/native/protected text, GPU, Azure, downloads, publication, contact or reset.

## Interpretation and decision


Next measure realistic alphabet/rule/consumption dimensions before historical fitting. A resource failure must be retained as incomplete computation, never interpreted as zero probability or a decoded word. Later floating arithmetic, word-mode inference, dictionary/open residual decomposition and source/unknown-literal fitting require their own registered qualification. No simple rate/restart grid is reopened.

## Plain-language explanation

**Question.** Can we count possible original words even if some are missing from a dictionary?

**Approach.** Build possibilities backwards and combine ones that have identical future consequences. Compare every result with a slower method that lists every short original and every way it can be written.

**Findings.** The probability and uncertainty calculations agree exactly on692 small examples. The saved checks also verify abbreviation counts and word lengths.

**Limitations.** This does not yet choose the best original word or translate anything. The language and ordinary letters are supplied, and bigger examples may be expensive.

**Next step.** Measure larger examples with strict time limits, then decide whether this method can support the historical practice decoder.
