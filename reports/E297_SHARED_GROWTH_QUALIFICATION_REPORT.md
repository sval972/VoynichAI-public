# E297: exact shared intermediate growth

Independent arithmetic audit PASS; 4/4 registered gates PASS. This reorganizes addition in the qualified E295 method and retains its source, writing denominator, original support and all labelled paths. [Protocol/proof](../experiments/E297_shared_growth_proof_and_protocol.md); [validation](../results/E297/v1/validation.json); [original resource failures](E296_REVERSE_OPEN_SCALING_REPORT.md).

## Method and verified result

At a fixed observation position, incoming original-suffix length and block growth depth, merge all intermediate contributions by the complete spelling-automaton/head state before growing further or choosing an action. Future operations depend only on that state and complete remaining suffix length; growth depth still determines rule eligibility and wildcard length. Extension, scaling and first-moment updates distribute over addition. Different observation positions, original lengths or block lengths remain separate. This preserves the original forward source factors and every previous path history; it is not pruning, a beam, a best-path calculation or a differently normalized language model.

All692 full scientific result vectors agree exactly with saved E295 results: probability, original-length posterior, rule/background/literal/opportunity counts, support and action-state counts. The independently frozen forward enumerator checks70,048 original terms, 8,312 labelled paths, 6,386 moment entries,254 source boundaries/tail bounds and all conservation identities. All20 scientific fixtures pass, comprising the16 unchanged E295 fixtures selected for this new class plus4 grouping-specific checks. The original fixture files/kernels/results remain unmodified.

Growth intermediate states total18,902 originally versus11,836 shared across the same692 cases; 234 cases use strictly fewer, none uses more. These counters measure this implementation's merged intermediate insertions; they do not establish a general complexity or wall-time speed claim. Exact action-state counts agree. Supported derivative checks52 pass at fixed tolerance1e-6, maximum absolute error6.75e-11; 18 unsupported scores remain unscored. Moment-disabled probability/length vectors agree exactly.

## Registered predictions and operations

- all692_exact_evidence_and_moment_comparisons_complete: **PASS**.
- source_boundaries_tail_and_action_conservation: **PASS**.
- evidence_only_equality_and_supported_scores_within_1e_minus6: **PASS**.
- operational_within_300seconds_1GiB_and_state_caps: **PASS**.

The last operational gate also requires at least one strict growth reduction. Producer2.645s, peak29.1MiB; independent audit45.547s including prior hashes. Closed guard wall times4.909/47.808s, no storage event. 34,554 prior hashes unchanged. No historical/native/protected input, downloads, source fitting, GPU/Azure, key/language/meaning adoption, publication/contact or reset.

## Interpretation and next decision

Observation: this reorganization preserves all tested arithmetic while reducing measured intermediate states. Inference: qualify it for a separately registered matched repetition of E296 controls and caps. Do not infer practical historical cost from these tiny examples or extend limits to manufacture an operational success. Word-mode decoding, floating computation and source/unknown-literal learning remain unqualified. Probability marginalization alone supplies no manuscript meaning.

## Plain-language explanation

**Question.** Can we avoid repeating the same work without losing any possible readings?

**Approach.** Combine equivalent possibilities earlier and check every probability and uncertainty count against the original calculation and a slower independent method.

**Findings.** All692 scientific answers stay exactly the same, and some intermediate work is reduced.

**Limitations.** This is an implementation result, not a translation or proof that real historical cases will be affordable.

**Next step.** Repeat the larger resource examples with identical limits and preserve the earlier failures.
