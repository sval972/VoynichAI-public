_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# The better rule still predicts too few junctions


This is a consequence of the [published E1109 TRAIN table](E1109_Q_PREFIX_REPORT.md), chosen after its result. [E1109](../experiments/E1109_Q_PREFIX_PROTOCOL.md) correctly found the doubled rule preferable to uniform placement. Both can be poor descriptions of the count. The old upper tails concern uniform placement. The new numbers below are **upper bounds under the doubled law**, with no fitted effect size, new score, multiple-view combination, confirmation or change of hypothesis status.

| Reading | Reported excess d | Reported log₂ ratio b | Maximum mean excess, rounded up | Upper bound on chance of at least the observed count |
|---|---:|---:|---:|---:|
| ZL | 42.840705 | 33.943611 | 20.097578 | 0.004419631031 |
| IT | 132.778870 | 102.495824 | 68.406120 | 0.000001911977 |

Only d and b enter the numerical evaluation. The two symbol conventions give the same relevant quantities within each transcription. The two transcriptions are related. No multiplication of probabilities is justified.

## Check of what was normalized

Each noninitial token is a slot. Keep page, exact word remainder after stripping one initial q if present, and SECOND, INTERIOR or LAST role. Fix which slots follow y and how many q assignments each stratum receives. The [collector](../src/statistics/q_prefix_conditioning.py) preserves the word ending with any nonempty base. E1109 reports no empty bases. A remainder itself beginning in q could only come from stripping one q and its stratum is deterministic. This is a conditional label model with supplied cuts and no additional target-length conditioning.

Let X count assignments of q after y over all strata. In a stratum of N slots with Y following y and K receiving q, a uniform K-subset gives count x with multiplicity

    a(x) = choose(Y,x) choose(N−Y,K−x).

[The exact engine](../src/statistics/conditional_layout.py) uses last_m for the overlap and sums observed counts and YK/N over strata, including forced counts. The [runner](../tools/run_E1109.py) measures the complete collection separately from group diagnostics and rounds its excess and log ratio to six places. The [audit](../tools/audit_E1109.py) reconstructed the masses by recurrence, with deterministic shifts and an exact tilted normalizer. The printed totals reconcile with the printed means by subtraction in each case. No per-group averaging or raw pooled odds enter.

Under law 1, strata choose independently and uniformly. Under law r, multiply every full assignment's probability by r^X and divide by E₁[r^X]. This is exactly the product of stratum tilts. For observed X = m+d with m = E₁[X], the log₂ likelihood ratio of 2 versus 1 is b = m+d − log₂ E₁[2^X]. Deterministic strata contribute one to the ratio and zero to the excess. Therefore for natural logs

    H(r) = log E₁[r^(X−m)],       H(2) = (d−b) log 2.

The same ratio holds for count masses since all assignments giving that count have the same tilt. The table and method establish this identity conditional on the original audit. No distributions or strata were retrieved.

## Bound without the missing stratum tables

**Factorization.** The count polynomial ∑ a(x) z^x is the coefficient of u^(N−K) in (u+z)^Y (u+1)^(N−Y). For Im z > 0 all u-roots lie on the segment from −1 to −z, which misses zero. So do the roots of every nonconstant derivative. Indeed a derivative root v away from the roots w satisfies ∑1/(v−w)=0, giving v as the average of w with positive weights proportional to 1/|v−w|², counting multiplicity. Common roots already lie on the segment. The order N−K derivative at zero therefore cannot vanish, including the nonzero constant when K=0. Complex conjugation rules out lower-half-plane zeros in z as well. Nonnegative coefficients exclude positive real roots.

Normalize at z=1. Each root −a, a ≥ 0, contributes (a+z)/(a+1) = 1−p+pz with p=1/(1+a). Zero roots encode forced successes, and missing degrees can be padded by p=0. A constant normalized polynomial is one. Products across strata thus give the law of a sum of independent Bernoulli variables. This represents a distribution, without asserting that written words or even slot labels are independent.

**Mean.** Each factor contributes log(1+(r−1)p) − p log r to H. Thus

    r H′(r) = Eᵣ[X] − m = (r−1) G(r),
    G(r) = ∑ p(1−p)/(1+(r−1)p).

G is nonnegative and nonincreasing for r ≥ 1. Integrating H′ from 1 to 2 gives H(2) ≥ (1−log 2) G(2), so the mean excess at 2 is at most C = H(2)/(1−log 2). Integrating from 2 to 3 gives H(3)−H(2) ≤ C(1−log(3/2)).

**Tail.** Apply Markov's inequality under law 2 to (3/2)^(X−m). Its expectation is exp(H(3)−H(2)). Thus

    Pr₂(X ≥ m+d) ≤ exp[C(1−log(3/2)) − d log(3/2)].

**Enclosure.** Allow ±0.000002 separately on both reported inputs for six-place rounding and numerical slack. This assumes the published numbers are accurate within that allowance. The bound cannot authenticate the old inputs or protect against a larger reporting error. Use high d and low b in C, then low d in the last negative term. The resulting log bounds rounded upward are −5.421699 and −13.167373. The probability column uses the unrounded enclosures. [Exact rational checks](../tools/junction_odds_bounds.py) bound log x for x in [1,2] with the positive series in (x−1)/(x+1) through power 41 plus a geometric remainder. For exponentiation, round the negative log up to 16 decimals and invert a lower Taylor sum for the positive exponential through degree 96. Final displayed bounds round up.

## Dependence allowed by the proof

Fix all other strata. For any specific assignment s, an upward swap puts a q currently outside Y into a free Y slot. Require joint mass P(s′) ≤ 2P(s) for **every** such directed edge, including edges out of zero-mass states. Let Mₓ be the mass of layer x at this fixed exterior. Summing the inequalities counts (K−x)(Y−x) forward choices per s and (x+1)(N−Y−K+x+1) reverse choices at x+1. Hence

    (x+1)(N−Y−K+x+1) Mₓ₊₁ ≤ 2(K−x)(Y−x) Mₓ.

On the feasible interval, divide by the positive layer weights under law 2. The ratios Mₓ / [2^x a(x)] are nonincreasing, including any terminal zeros. After normalization the two masses can cross only from above to below, so every conditional upper tail is at most its law-2 counterpart. Singletons give equality. Only positive-probability exteriors need conditioning.

For any fixed ordering of strata, average the conditional tail over unspecified future assignments given the past. The comparator is the same fixed stratum law at each exterior. Sequentially use fresh uniforms to couple each conditional count to its independent law-2 quantile, sampling the detailed assignment within the selected layer as needed. Counts are coordinatewise bounded almost surely. The same total mean ceiling and upper tail follow. Within-layer uniformity and independent strata in the candidate law were never required.

**Strongest objection.** A restriction on marginal propensities need not control swaps after fixing *everything else*. In 60 identical strata each with one y slot and one other slot and exactly one q, make one shared choice for all strata. With probability 2/3 put q in every y slot, otherwise put it in none. Each stratum has exactly the doubled-law marginal distribution. The all-success chance is 2/3 instead of (2/3)^60. The derived doubled-law cap for that threshold is below .004904. A mixed configuration has zero mass even though a single upward swap from it can reach the all-success configuration.

Here the **assignment** odds are 2 but the ordinary marginal q odds ratio between the two kinds of slot is 4 because their success probabilities are complementary. Even setting the shared success probability to 7/12 gives ordinary marginal odds ratio (7/5)² = 1.96 and all-success chance 7/12. The failure persists with small independent noise. A copied schedule, latent line state, or omitted base-specific restrictions can likewise make a swap impossible or too favorable. A mixture still obeys the bound if each component obeys every inequality on the same margins. Conditioning on a different population, forcing line totals or filtering arrangements can change the law. Dependence alone neither defeats nor establishes the bound.

## Reproducibility and decision

Run `python -I -S -B tools/junction_odds_bounds.py`. Direct subset enumeration checked the polynomial masses, swap degrees, means, likelihood normalization and inclusive Markov bounds on 289 margin choices including empty, deterministic and skew cases plus a mixed four-stratum example, 509 thresholds in all. Checks included 1,018 small joint laws satisfying the directed inequalities with nonnegative integer weights, and two unequal-stratum constructions penalizing specific joint configurations, one with zeros. The replicated-choice counterexamples were checked separately. No original producer or earlier operation ran.

