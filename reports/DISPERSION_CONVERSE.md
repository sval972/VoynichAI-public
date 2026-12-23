_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# What would a small spread across groups tell us? | 19 December 2026

**All four invented layouts meet the 80% requirement in both directions.** A sufficiently small spread can rule against one specified large variation model. A large spread can challenge the common rule. Neither outcome identifies the true model. In fact, with the moderate alternative **both** rules are rejected about 52% of the time at ZL size and 99% at IT size. These are artificial probabilities, independent of the historical phrase calculation.

## Fixed comparison


* Common means one arbitrary positive multiplier for every overlap. Conditioning cancels it. Reject for the inclusive upper tail at most 1/20.
* Wide means each group independently chooses 1 or 16 with equal probability **before** conditioning. Reject for its inclusive lower tail at most 1/20. This is the single additional decision.
* Moderate means the same construction using 2 or 8. It is a sensitivity example. No fitted threshold, tie randomization or choice of preferred layout.

If a group's full polynomial is c x^a P(x), a is its forced minimum and c can include any common divisor. Its tilted generating function is x^a P(rx)/P(r). Thus the same shift factors out of both terms of each normalized mixture. Subtract the sum of shifts from K and shift each group count by its own minimum. Every conditional probability is unchanged under this bijection. The mean shifts equally and the variance stays fixed, so all scores and rejection decisions stay fixed. Deterministic groups reduce to 1. The argument requires translating K as well.

Use the [same integer polynomial engine](../tools/conditional_group_dispersion.py) for the joint mass of total and statistic. [Both directions](../tools/dispersion_both/core.py) compute the common upper cutoff U and wide lower cutoff L, reversing the sign of J for the latter. Exact positive multipliers give the same support. On supported values, U ≤ J ≤ L rejects both, and L < J < U rejects neither. A gap requires a supported value strictly between the cutoffs. Adjacent rejection regions can partition the support. Empty regions use cutoffs beyond the relevant extreme. For moderate, weights for J ≥ max(U,L+1) always reject common alone and can be counted by exact subtraction.

## Invented opportunities

Keep half the slots in each stratum marked and half cued. The balanced cases deal sixes then fours cyclically. The uneven cases first assign 15 sixes and one four to one ZL group (94/420) or 40 sixes to one IT group (240/1,598). Continue the original sequence of remaining strata over the other groups only. [Checks](../tools/dispersion_both/benchmark.py) require identical multisets of margins, 22 sixes and 72 fours in 16 groups with K=148, or 253 sixes and 20 fours in 26 groups with K=532. K here is artificial, confined to those strata.

Probabilities below are conditional on K. Size is rejection under the tested law. Power is rejection under the other specified law.

| Layout | U / L | Common size | Wide size | Reject common under wide | Reject wide under common | Reject common / wide under moderate |
|---|---:|---:|---:|---:|---:|---:|
| ZL balanced | 21 / 37 | .039398 | .043795 | .999581 | .999874 | .579912 / .936129 |
| ZL uneven | 21 / 38 | .040048 | .048934 | .999626 | .999915 | .580969 / .944783 |
| IT balanced | 31 / 162 | .047844 | .049982 | 1−1.120e−19 | 1−1.061e−25 | .994766 / .999999814 |
| IT uneven | 30 / 152 | .049383 | .045839 | 1−1.832e−19 | 1−1.075e−23 | .993951 / .999999148 |

Concentrating opportunities changed both ZL powers by less than 0.005 percentage points each and both IT powers by less than 10⁻¹⁵ points. The moderate ZL probabilities changed by about +0.106 and +0.865 points respectively, IT by −0.0815 and −0.000067 points. These examples preserve balanced margins within every stratum. They do not cover arbitrary sparsity or imbalance.

### Four disjoint outcomes

| Layout | Generating law | Reject common only | Reject wide only | Both | Neither |
|---|---|---:|---:|---:|---:|
| ZL balanced | Common | 0.0001260349 | 0.9606020 | 0.03927196 | 0.000000 |
| ZL balanced | Wide | 0.9562049 | 0.0004187353 | 0.04337638 | 0.000000 |
| ZL balanced | Moderate | 0.06387149 | 0.4200878 | 0.5160407 | 0.000000 |
| ZL uneven | Common | 0.00008534678 | 0.9599516 | 0.03996302 | 0.000000 |
| ZL uneven | Wide | 0.9510665 | 0.0003736239 | 0.04855988 | 0.000000 |
| ZL uneven | Moderate | 0.05521741 | 0.4190308 | 0.5257518 | 0.000000 |
| IT balanced | Common | 1.060614e-25 | 0.9521563 | 0.04784371 | 0.000000 |
| IT balanced | Wide | 0.9500180 | 1.119545e-19 | 0.04998199 | 0.000000 |
| IT balanced | Moderate | 1.859719e-7 | 0.005234333 | 0.9947655 | 0.000000 |
| IT uneven | Common | 1.074534e-23 | 0.9506170 | 0.04938304 | 0.000000 |
| IT uneven | Wide | 0.9541612 | 1.831563e-19 | 0.04583881 | 0.000000 |
| IT uneven | Moderate | 8.523740e-7 | 0.006049093 | 0.9939501 | 0.000000 |

All four benchmarks have overlapping rejection regions. The zeroes in the last column are exact. A two-group example with one two-slot switch per group and one total overlap instead has two possible allocations with the same score. Both inclusive tails are one. Neither law can be rejected. This prevents interpreting non-rejection of one law as rejection of the other in general.

## Checks and limits

Direct labeled assignments, normalized mixtures and direct tail sums agreed with both directions for 56 small conditional cases including forced overlap, zero variance, singleton supports and ties. Exact controls also included scaling, translations, 351-digit skew and explicit gap, meeting and overlap cutoffs. The four larger jobs used about 0.45, 0.39, 25.56 and 27.00 CPU seconds respectively, each under 74 MiB peak. Reproduction from project root uses `python -I -B -S tools/dispersion_both/benchmark.py test`, then the same script with arguments ZL or IT followed by balanced or uneven. Use bounded local jobs as in the [inspection procedure](../experiments/DISPERSION_POWER_INSPECTION.md).

The gate warrants considering a **retrospective power calculation only**. Shared schedules, selective inclusion and role or fitted-fold differences can violate the common law. The [earlier examples](CONDITIONAL_GROUP_DISPERSION.md#attempts-to-break-the-interpretation) show that conditioning can hide real differences too. A small spread tests only this particular independent wide mixture. Neither direction identifies a language or a mark's ownership. No historical distribution or realized group score entered.
