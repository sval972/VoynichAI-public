# What this ending comparison can detect

21 December 2026 · Supporting calculations for [E2424](../E2424_UNSEEN_ENDINGS_DECISION.md). The [plan](PLAN.md) fixed both the answer simulations and the independent spelling inventories before counting. All comparisons here are conditional calculations or inventions.

## Artificial answers on the fixed questions

For a permissible ending e, set \(g_e=\log_2(q_e/p_e)\). Under either law r the single-answer mean is \(\mu=\sum r_e g_e\), and the variance is \(v=\sum r_e(g_e-\mu)^2\). The mean is nonpositive under p and nonnegative under q by the log inequality. Query keys are exact base plus fitting fold. For event weight \(a_i=1/(\#sheets \times n_{sheet(i)})\), each key contributes \(\mu \sum_i a_i\) and either \(v\sum_i a_i^2\) under independent answers or \(v(\sum_i a_i)^2\) under a shared answer, including terms across sheets. Different keys are sampled independently. Fixed contexts need no between-base variance term. For n independent draws conditional on one randomly selected base the unconditional variance of their mean is \(\operatorname{Var}(\mu)+E(v)/n\), with a single division by n.

The analytic and empirical figures are bits per eligible event. Variances in the table are multiplied by 100,000. Observed variance uses divisor 100. Each row has 100 draws. Minimum counts gains ≥.001. Full additionally requires beating F, positive gain after every single sheet omission and ≥95 wins in each control. Each row concerns only one reading.

| Reading | Law | Answers | Exact mean | Simulated mean | Exact variance ×10⁵ | Simulated variance ×10⁵ | Minimum | Full |
|---|---|---|---:|---:|---:|---:|---:|---:|
| IT | p | independent | −.006175 | −.005863 | 5.525 | 5.186 | 19 | 0 |
| IT | p | shared | −.006175 | −.008023 | 7.369 | 5.494 | 10 | 1 |
| IT | q | independent | .006055 | .005813 | 5.501 | 4.827 | 75 | 15 |
| IT | q | shared | .006055 | .007085 | 7.243 | 7.811 | 75 | 5 |
| ZL | p | independent | −.006272 | −.006199 | 9.021 | 8.484 | 24 | 0 |
| ZL | p | shared | −.006272 | −.005147 | 11.718 | 10.429 | 28 | 1 |
| ZL | q | independent | .006104 | .004450 | 8.199 | 7.787 | 70 | 4 |
| ZL | q | shared | .006104 | .005941 | 10.716 | 12.603 | 67 | 3 |

Even q-generated answers rarely met all requirements. Sharing raised the exact variance under q by about 32% in IT and 31% in ZL. A simulation proportion based on 100 draws has standard error up to five percentage points. Zero observed successes is compatible with nonzero probability. These laws impose specific conditional independence and calibration. They cannot set a universal detection limit or a manuscript significance level. The IT and ZL records include every conditional moment and draw. [Tiny joint enumeration](../../tools/test_ending_transfer.py), [independent moments](../../tools/ending_audit.py) and [reconstruction of all 800 simulated gains and omission minima](../../tools/ending_account.py) passed before closure.

## How far doubling can move a probability

After novelty filtering, let the fraction f of eligible donors have an overlap with the query inventory. Let B and C be the average residual distributions with and without overlap. Equal votes give \(U=fB+(1-f)C\). Extra votes give \(W=(2fB+(1-f)C)/(1+f)\). Both mixtures contain half of F. Subtraction gives

\[
 q-p=\frac{f(1-f)}{2(1+f)}(B-C).
\]

The same coefficient multiplies the total variation between B and C, which is at most one, with equality for disjoint supports. The derivative has sign \(1-2f-f^2\), so the supremum is \((3-2\sqrt2)/2=0.0857864\) at \(f=\sqrt2-1\). A finite inventory has rational f and can approach this value with disjoint donor groups. With two overlapping donors each offering only ending b and three others offering only c, TV is 3/35. If F(b)=1/3, then p(b)=11/30, q(b)=19/42 and the likelihood ratio is 95/77, a gain of about .3031 bits. This example sets a component probability illustratively. The largest observed TV in both readings was also 3/35.

For nondegenerate f the pointwise ratio is a weighted average of 1 for the common fallback, \(2/(1+f)\) for the overlapping component and \(1/(1+f)\) for the rest. The nonzero F makes the outer inequalities strict, hence gains lie between −1 and +1 bit. No donors gives F in both models. Zero or unanimous overlap or B=C gives identical p and q. With donors but neither group offering an ending, its probability is F/2 in both. That loses one bit relative to F even when the donor weighting cannot matter. Conversely q/F is always at least 1/2, with no analogous one-bit upper guarantee for rare fallback events.

The bound applies because both donors and fallback are conditioned **before** mixing. Every T loses S, empty residuals drop, each remaining donor renormalizes separately and F loses S only after smoothing. If one instead conditions already mixed laws P,Q on a common event E, every gain on E shifts by \(\log_2(P(E)/Q(E))\). The ratio stays within a factor of two either way if its preconditioning maximum divided by minimum was at most two. The smaller TV bound need not survive. On two disjoint supports with relative multipliers 2 and 1, conditioning can leave mass t on the first in one law and \(2t/(1+t)\) in the other. The difference can approach \(3-2\sqrt2\) when t approaches \(\sqrt2-1\), e.g. by retaining almost no common fallback mass and suitable fractions of the two supports. This is algebra only. No alternate fit was run.

## Spelling classes without word order

Each [invented inventory](../../tools/ending_inventions.py) has 40 bases with the same length, first sign and last three signs. Twenty bases draw from one set of ten endings, twenty from a disjoint set, or all draw from the same twenty. Each independently takes two to four different fitting endings, followed by one further uniform draw without replacement. Held spellings are all absent from fitting. Neither class membership nor a candidate answer is provided. At least six genuine class choices remain. No sentence, meaning or grammar exists.

| Mean per inventory, 20 inventories per law | Two classes | Independent uniform |
|---|---:|---:|
| q gain over p, bits | +.177511 | −.013922 |
| Range | +.152926 to +.207110 | −.050817 to +.006686 |
| q gain over F | +.309176 | −.021949 |
| q gain over mean T control | +.180483 | −.009760 |
| q gain over mean A control | +.115402 | −.004882 |
| T wins, min / median / max | 99 / 99 / 99 | 0 / 23.5 / 82 |
| A wins, min / median / max | 99 / 99 / 99 | 0 / 30.5 / 94 |
| ≥95 wins in both | 20/20 | 0/20 |
| Donor ending entries before → after removal of S | 4,602 → 3,955.7 | 4,602 → 3,927.5 |
| Empty donors per 1,560 possible directed links | 22.50 | 10.35 |
| Remaining overlapping donors | 475.00 | 584.35 |
| Recorded endings offered per 40 | 40 | 39.75 |

Each query used all other bases. These are equal-base diagnostics with no sheet decision. Both controls respond to ordinary spelling classes. Neither distinguishes them from a grammatical explanation.

For M equally available endings, s known and donor size k, the expected number remaining is \(k(1-s/M)\). Conditional on a nonempty residual the overlap probability is \(1-\binom{M-s}{k}/(\binom{M}{k}-\binom{s}{k})\) when the denominator is positive. For M=6, s=2, k=1 through 5 this is 0, 4/7, 4/5, 14/15 and 1. Conditioning on both sizes would fix the flag. In the uniform case symmetry gives expected residual mass \(1/(M-s)\) at any particular unknown ending for a surviving donor.

As a further exact check take two classes of three endings each, one known and two donors of size two, one from each class. The same-class donor includes the known ending with probability 2/3 and places expected mass 1/2 on the randomly held same-class answer under either flag. The other cannot hit. Equal votes therefore give expected donor mass 1/4 and doubled votes give \((2/3)(2/3)(1/2)+(1/3)(1/2)(1/2)=11/36\). If both draw independently from all six, both give 1/5 by symmetry. Enumeration verifies the two results. Expected mass and expected log score are different quantities. The 40 receipts include one class example and one uniform example. Read all with `python -I -B -S tools/ending_inventions.py read`. No new native run.
