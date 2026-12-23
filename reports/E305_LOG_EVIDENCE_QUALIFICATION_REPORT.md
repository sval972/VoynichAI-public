# E305: approximate log-domain evidence and conditional moments

Independent exact-forward audit PASS; 4/4 registered gates PASS. This is **binary64 numerical approximation**, separate from preserved exact E295/E297/E303 answers. All692 complete action/growth counts match E297 exactly;14scientific fixtures pass. [Protocol](../experiments/E305_log_evidence_qualification_protocol.md); [pre-registration scheduling clarification](../experiments/E305_independent_parallel_qualification_amendment.md); [validation](../results/E305/v1/validation.json).

## Method

Exact E303 model-input/source validation and complete immutable positive source rows remain. A separate log-row mapping converts positive rationals without prematurely converting an underflowing probability tofloat. Probability products use log addition; alternative path sums use logaddexp. The E297 states, masks/normalization, grouping, emission overlap and action/growth counter rules remain; no state/path beam/pruning or original-length oracle. All source codepoints and paths remain represented.

Full moments store logmass plus conditional expected rule/background/literal/context counts. Multiplication changes logmass only; action increments its labels; addition combines expectations by log-relative weights. Shared event dictionaries are never mutated in place by another branch: additions rebind and actions copy. This replaces large unnormalized rational numerators with labelled approximate conditional counts. Extremely negligible relative weights can round tozero; retaining states does not make floating arithmetic exact or globally certified.

Support depends on a finite complete logmass. A zero exponentiated display value is labelled underflow and does not imply unsupported input. A completed empty graph is separately unsupported/log_evidence=null. Invalid exact source rows and nonfinite supported arithmetic raise errors. Most-probable original-word search is still absent.

## Independent checks

The frozen exact forward enumerator supplies70,048 original terms/8,312 labelled paths/6,386 moments and254 source boundaries. All692 approximate evidence/moments/length vectors satisfy limits chosen before tests: absolute log/moment error1e-10, normalization/action/length conservation1e-9. Statecounts/support agree exactly with saved E297; full/evidence-only logvalues agree within their declared approximation limit.

Maximum observed log error1.24e-14, normalized moment error9.77e-15, boundary error7.11e-15. All52supported finite-difference scores pass unchanged1e-6 tolerance/1e-5step, maximum error2.4e-10;18unsupported scores remain unscored. Approximate analytic scores also match exact reference within1e-10.

Two analytical positive-EOS literal sources test probabilities below display range:400characters atp=1/10, andtwo characters atp=1/10^1000. Both remain supported with finite log evidence and explicit display-underflow; length/literal counts are correct. Maximum extreme log error3.07e-12. Fourteen fixtures cover Unicode/boundaries/overlaps/collisions/nonmatching normalization/source mutation/alias isolation/invalid sources/caps/nonfinite arithmetic. This set is not a certified error bound for long historical graphs.

Registered gates:

- all692_approximate_probabilities_moments_and_counters_within_frozen_tolerances: **PASS**.
- all254_source_boundaries_and_conservation: **PASS**.
- all52_supported_scores_and_two_extreme_positive_support_controls: **PASS**.
- all14_fixtures_and_operational_300seconds_1GiB: **PASS**.

Producer1.443s, peak30.1MiB; independent numerical audit6.292s, closed guard wall times2.940/47.814s. 34,807 prior hashes intact; no storage event. The scheduling amendment was frozen before scientific tests: source-free qualification ran independently while E304 retained fixed historical inputs/caps. No E304 evolving numerical result or historical/native/protected text entered these controls/tolerances. No GPU/Azure/downloads/publication/contact/reset.

## Decision and limits

Numerical qualification supports a separately registered narrowly checkable historical resource experiment only after E304's completed audit. Preserve exact resource failures and explicit binary64 approximation. The background-only one-marker case admits an independent forward source-length reference and algebraic moments; its predicted118,431states exceed the old60,000cap, so a new declared budget must precede execution. Rule-bearing/longer observations need different references and reachable-state analysis. No unknown language/map/key/word or manuscript meaning has been recovered by this qualification.

## Plain-language explanation

**Question.** Can the method avoid giant fractions while keeping tiny possible readings visible?

**Approach.** Calculate with logarithms and compare with exact examples under rounding limits chosen before testing.

**Findings.** All692 controls match within very small errors; all14tests pass. Two probabilities far too small to display still remain correctly supported.

**Limitations.** Numerical rounding is now explicit. These are artificial examples, and larger searches can still exceed limits. This has not deciphered Voynich.

**Next step.** Finish the historical exact-resource audit, then test one independently checkable historical marker case with a mathematically justified state budget.
