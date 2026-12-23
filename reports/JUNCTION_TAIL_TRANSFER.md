# Even two linked spelling decisions fall short under a specified law

20 December 2026 · **Both TRAIN readings clear the retrospective 1% comparison at k=2.** If each independent choice can affect at most two spelling strata after fixing all margins, and each stratum obeys the stated local limit, the chance of reaching the recorded total is at most **0.398% in ZL and 0.000048% in IT**. Neither bound says how many choices were actually shared. [Copying examples and limits](PHRASE_SHARING_SCOPE.md) show how the assumptions can fail.

The [earlier moment at a single tilt](JUNCTION_SHARED_CHOICES.md) left ZL open for two strata. A published tail lets us bound a better moment without fitting a multiplier. This is another use of exposed summaries. It neither changes an original decision nor supplies confirmation. No result object, allocation, validation evidence or new observation entered.

## Verify the common units first

[E1109 report](E1109_Q_PREFIX_REPORT.md), [protocol](../experiments/E1109_Q_PREFIX_PROTOCOL.md), [analysis](../src/statistics/q_prefix_conditioning.py), [integer convolution](../src/statistics/conditional_layout.py), [runner](../tools/run_E1109.py) and [auditor](../tools/audit_E1109.py). An eligible noninitial slot supplies an initial q flag and the indicator that the preceding word ends in y. Keep the complete page, exact remainder after stripping one optional q, and SECOND, INTERIOR or LAST position class. No empty base occurred. Hold each stratum's slots, preceding cues and mark count fixed. The score T is the total number of marked cued slots, including deterministic contributions.

P independently allocates marks uniformly within strata. Q gives each full allocation weight proportional to 2^T. The runner calls measure on the whole bank before separate group diagnostics. Both convolution and independent recurrence sum masses **at or above** the pooled observed t. The likelihood multiplies stratum normalizers with the same overlap score. The audit compares exact ratios, excesses, tails and the whole distribution. The table uses raw upper tails before the four-view Holm step. Duplicate symbol conventions give no independent evidence.

| TRAIN | t | d = t − E_P T | b = log₂ likelihood ratio Q/P at t | u = P(T≥t) | Variable slots |
|---|---:|---:|---:|---:|---:|
|ZL|728|42.840705|33.943611|4.52284 × 10⁻¹⁸|420|
|IT|1,600|132.778870|102.495824|4.01473 × 10⁻⁴⁷|1,598|

## Why an upper tail under P helps

Let Xᵢ be the stratum overlaps. Conditional on the fixed information, require each candidate Xᵢ to be stochastically dominated by its Q marginal at every threshold. Also require independent sources with each entering at most k of these functions over the **whole conditional domain**. A different graph for each draw does not suffice. For any s≥1, Markov applied to s^((T−t)/k) and [iterated Hölder](JUNCTION_SHARED_CHOICES.md) give

    Pr_candidate(T≥t) ≤ [E_Q s^(T−t)]^(1/k).

At each integration use exponent k on each of at most k affected factors, adding constants one. Each final kth moment is bounded by its Q counterpart because s≥1. The product factorizes under Q. The same argument with Hölder across k mutually independent-within-color classes suffices. A restriction on unconditional slot odds alone does not.

The tilt ratio gives Q(T=t)=2^b P(T=t)≤2^b u. This bounds a **point**. In fact Q(T≥t)≥2^b u, since the likelihood ratio increases with T. The following steps supply the missing upper bound.

1. The [factorization and mean proof](JUNCTION_ODDS_ADEQUACY.md) gives a forced offset plus W nonconstant Bernoulli factors under P. Tilting by two preserves this form. For completeness, the overlap polynomial is the coefficient of v^(n−m) in (v+z)^y(v+1)^(n−y) with m marks and y cues. For Im z>0 every nonconstant v derivative has roots only on the segment from −z to −1, away from zero. This excludes upper half-plane zeros of the coefficient, and reality and nonnegative coefficients force all zeros real nonpositive. After removing the offset, the product has consecutive positive log-concave coefficients by Newton's inequalities. Exponential tilting leaves log-concavity intact.
2. H(r)=log E_P r^(T−E_P T) has H(2)=(d−b) log 2. For factor probabilities p, rH′(r)/(r−1)=Σ p(1−p)/(1+(r−1)p) decreases. Integration from one to two gives E_Q T−E_P T≤H(2)/(1−log 2), at most 20.097578 and 68.406120 respectively. Even with the stated slack both are below d.
3. For an interior t, tilt Q by s^T until the mean reaches t. The derivative of this mean with respect to log s is the tilted variance, strictly positive for a nonconstant law. The mean increases continuously from below t to the top support point in the limit. Hence some s>1 works, minimizing the moment. At the upper endpoint use s→∞. In either case, with h the tilted count mass,

       E_Q s^(T−t) = Q(T=t) / h(t).

   At the endpoint h(t) tends to one. If the mean already equals t, s=1 suffices. A constant law cannot have the observed positive excess.
4. For any such log-concave mass with integer mean t, interpolate log h linearly between successive integers. Concavity gives log h(t)≥Σ h(i) log h(i). Concavity of log applied to 1/h(i) gives Σh(i) log(1/h(i))≤log(W+1). Alternatively choose a supporting slope a for log h at t. Then h(i)exp(−a(i−t))≤h(t). Summing and using exp(x)≥1+x gives (W+1)h(t)≥1 because the linear term sums to zero. Uniform plateaus can attain equality.

Thus the tail is at most **min(1,[(W+1) 2^b u]^(1/k))**. No choice of fitted odds, recovery of the tilt, or assumption about individual stratum identities is required.

## Certificates

Each width min(m,y,n−m,n−y) is at most half its slot count. Independently, each [audited global mass](../tools/audit_E1109.py) has W+1 points, including each forced shift once. The audit adds lengths outside the group loop, once per view. Since both variable tables agree across conventions, 1,132=2(W_ZL+W_IT+2). Each Bernoulli contributes log(1+p)−p log 2≤−log(log 2)−1+log 2 to H(2). The lower H values require 104 and 352 factors respectively, so W_IT≤564−104=460. This refinement uses a published support identity only.

Allow ±.000002 each on d,b and ±10⁻²³ or ±10⁻⁵² on u. Bounds below are probabilities rounded up. The last k column uses the unrounded inequalities and natural k≥1.

| Reading and width ceiling | k=1 | k=2 | k=3 | Last k certified at 1% |
|---|---:|---:|---:|---:|
| ZL 210 |.000015766682210|.003970728171191|.025075336592928|2|
| IT 799 |.000000000000230|.000000479217572|.000061238116240|6|
| IT 460 |.000000000000133|.000000363779485|.000050959536463|6|

For k=2, the largest tolerated upper tail including slack is 10⁻⁴/[(W+1)2^(b+.000002)]. Approximately 2.8686124 × 10⁻¹⁷ ZL and 1.7482034 × 10⁻³⁸ IT (3.0337586 × 10⁻³⁸ with W≤460). Keeping additive slack fixed, the break-even multiplier on the printed central tail is between 6.34250 and 6.34251 in ZL, between 435,447,311 and 435,447,312 in IT or between 755,656,939 and 755,656,940 with refinement. A larger tail beyond the cutoff loses this certificate. Failure to certify a higher k is not evidence that a candidate law attains 1%. Never multiply the two readings' chances.

## Checks and failure cases

* [Rational certificate](../tools/junction_tail_transfer.py) bounds log 2 by the atanh series and 2^b by factoring out the integer exponent and enclosing the remaining positive series. Each decimal boundary is checked by raising it back to k. [Independent check](../tools/check_junction_tail.py) compares in log space with a different positive expansion of −log(1−z), brackets the break-even factors and uses a rational tangent to bound the maximum factor contribution. Run each with Python `-I -B -S`. Both agree. An initial absolute precision assertion on 2^b failed at large scale. The relative assertion and direct upper and lower decimal tests now pass. An independent tangent at 1.44 was too loose for the 104-factor step. Moving it to 1.4427 preserves a global upper bound and verifies the step.
* Checks included 422 threshold cases with asymmetric tables, offsets and top endpoints, 59 small integer-mean log-concave cases, duplicated pairs and a chain of overlapping independent inputs. In the chain the adjacent ternary inputs score a hit if they sum to at most two. Each hit probability is 2/3. The checks include exact rational moments at multiple s and the endpoint limit.
* Gaps matter. For Q weights 299,1,100 at 0,4,10, t=4 is above the mean. Reverse the tilt to get P. The putative k=1 bound is 11(1+100/64)/400, below the actual 101/400. Also the mass equally split at 0 and 2 has zero at its integer mean. With P binomial (60,1/2), Q binomial (60,2/3) and t=1, the mean tilt would go the wrong way and the proposed bound fails. The [line-margin comparison](JUNCTION_SHARED_CHOICES.md) admits gaps and is separate.

The main limit is scientific. We have a conditional exclusion at an exposed threshold, without evidence that a physical copying process meets either assumption. No change to earlier scores, scopes or holds.
