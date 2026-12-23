# E326: exact qualification of whole-family refusal

Independent exhaustive qualification PASS; 4/4 registered gates PASS. All 982 small sequence cases agree exactly. This qualifies a rule for rejecting a supplied artificial family; it does not calibrate manuscript language identification or translation confidence. [Frozen protocol](../experiments/E326_composite_refusal_qualification_protocol.md); independent validation.

## Method and assumptions

Apply established universal inference, documented in [Ramdas et al. (2023), section3.3.1 equation16](https://arxiv.org/pdf/2210.01948v2). The versioned primary PDF and receipt are preserved in LR026, including the initial socket-permission failure and successful identical-source retry. No novelty claim. [Bounded methods note](LR026_UNIVERSAL_INFERENCE_METHOD_NOTE.md).

For a fixed finite family of independent categorical profiles, calculate the likelihood of the complete ordered sequence under every member. Q is a proper sequential Dirichlet(1/2) mixture, with probability of an ordered sequence rather than its multinomial count class. Divide Q by the maximum **whole-sequence** family likelihood. This E statistic is dominated, under each null member, by Q divided by that member's likelihood, a nonnegative test supermartingale. E itself need not be a martingale. A threshold20 crossing has false-family-rejection probability at most1/20 for each fixed member under these assumptions, including repeated monitoring. This is a bound for one stream, not simultaneous error control across many streams.

A candidate posterior asks which listed explanation ranks highest; it cannot certify that the list includes the truth. A fixed fixture has candidate-class posterior above99% while the whole-family refusal threshold is exceeded. That possibility demonstration is not a measured false-selection rate. Not rejecting a family does not establish that it is true.

## Exact observations

Four fixed families cover positive and partially/disjointly supported binary and ternary distributions. All prefixes through length6 binary and length5 ternary are preserved: 982 nodes, 614 terminal sequences and1,228 null-terminal likelihood bindings. Twelve scientific fixtures pass, including equality at a threshold, duplicate-description invariance, whole-sequence maximum, exact underflow and invalid inputs.

Independent sequential predictive updates agree with the producer's count-based rising products. All368 nonterminal conditional-consistency checks and26 length-wise Q normalizations agree exactly. All52 expected E values under null members are <=1. All24 any-prefix rejection-probability bindings are <=1/threshold for thresholds2,4,20. Complete rational bound checks are saved in probability ledger.

Zero likelihood under the entire family gives an explicit support-refusal reason and e_value=None; it is not silently represented by infinity or a very small float. All null members assign those sequences zero mass. Nonzero exact masses remain supported even when a floating display would underflow.

Registered gates:

- all982_nodes_12_fixtures_exact: **PASS**.
- all368_conditional_checks_26_normalizers_exact: **PASS**.
- all52_null_expectations_24_crossing_bounds_valid: **PASS**.
- operational_300seconds_peak512MiB: **PASS**.

Producer 0.585s / peak 23.64 MiB. Independent arithmetic 0.292s / total 42.653s; 35,862 prior bindings intact. Both guards closed without physical storage events. CPU only, no native/protected corpus, GPU, Azure, publication, researcher contact or reset.

## Limits and next step

The theorem requires the tested family to be fixed appropriately and the numerator to be a proper sequence distribution. It does not apply automatically to dependent manuscript words, retrospectively chosen models or feature designs influenced by evaluation data. Small exact arithmetic tests check implementation, not broad rejection power. Register E327 with deliberate missing sources and changed writing channels, threshold20, frozen sample sizes and retained false confidence/undetected cases. Return the conclusions to useful native TRAIN mechanism and historical/physical questions rather than treating a successful control as decipherment.

## Plain-language explanation

**Question.** Can a model reject every answer in its list, rather than confidently selecting a poor one?

**Approach.** Use an existing statistical rule, compute small cases exactly and check its error bounds with a separate calculation.

**Findings.** All checks agree. Candidate confidence and whole-family refusal can give different answers, as they should: the best item in a bad list can still be bad.

**Limitations.** This checks the mathematics on artificial independent data. It may miss close wrong sources, and it cannot tell us the manuscript's language or meanings.

**Next step.** Generate data whose real source is deliberately absent from the list, then measure whether the frozen rule notices.
