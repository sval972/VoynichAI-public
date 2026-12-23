# How much context variation could explain the pooled junction association?

19 December 2026 · Arithmetic on a published TRAIN table and inventions only. **Two contexts suffice even with independent flags in each.** If both conditional odds ranges have the same ceiling, that ceiling must allow roughly 19.18-fold variation in ZL and 16.32-fold in IT under independence. Fourfold on both sides falls short even allowing the local odds ratio to reach two. These are exact constraints on matching the selected proportions in expectation. A finite sample could depart from its expectation.

## Population and prior work

[E1449](E1449_RECOMBINED_BOUNDARY_COUPLING_REPORT.md) removed one optional final y from the left word and one optional initial q from the next word within a line. The following word's role was second, last or interior, with second taking precedence. [Protocol](../experiments/E1449_RECOMBINED_BOUNDARY_COUPLING_PROTOCOL.md) and [code](../tools/E1449.py) require both remainders nonempty and at least three fitting examples apiece on the same side in the same role, but no fitting instance of their ordered pair in any role. Fitting excluded the target physical group's fold. With indices y then q, the four counts are (N−Y−Q+D, Y−D, Q−D, D) where D counts both flags.

| Reading | Nonempty minus unsupported minus familiar pair | Retained / groups | 00 | 10 | 01 | 11 | Pooled cross-product ratio R |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL | 4,995 − 3,488 − 479 | 1,028 / 40 | 492 | 294 | 58 | 184 | 7544/1421 ≈ 5.308937 |
| IT | 12,645 − 7,178 − 1,924 | 3,543 / 45 | 1,785 | 1,118 | 165 | 475 | 56525/12298 ≈ 4.596276 |

The 36 empty cases (5 and 31) are already outside those denominators. Each occurrence has unit weight here. E1449 compared log forecasts with matched fitted marginals at odds ratios 1, 2 and 1/2, giving each group equal weight. Positive coupling versus independence gained .00079 bits in ZL and lost .00185 in IT, with both intervals crossing zero. Strong pooling is compatible with that unresolved predictive result. The fitted probabilities are not bounds on true conditional odds.

[Earlier assignment odds](JUNCTION_ODDS_ADEQUACY.md) apply to [E1109](E1109_Q_PREFIX_REPORT.md) swaps at fixed right remainder, page, role and q count. [E1248](E1248_Q_LINE_MARGIN_REPORT.md) additionally respects line totals. Neither conditions on the E1449 novelty selection. [E1378](E1378_SAME_WORD_EDGE_COUPLING_REPORT.md) compared two edges of one word, [E1386](E1386_CURRIER_BOUNDARY_TRANSFER_REPORT.md) examined cross-cohort transfer, [E1429](E1429_STRIPPED_BASE_Q_SIDE_REPORT.md) checked side dependence in q counts and [E1448](E1448_NOVEL_BASE_TERMINAL_Y_REPORT.md) forecast one flag on unfamiliar bases. I found no equivalent bound in these local precedents. No general priority claim. All closed predictions stand.

## Sharp mixture bound

Let π_s be arbitrary context probabilities and p_ij,s the strictly positive cell probabilities in context s. Write P for the pooled table and R=P11 P00/(P10 P01). Within context define A=p10/p00, B=p01/p00 and C=p11 p00/(p10 p01) ≤ c. The two odds refer to the other flag being **absent**. Suppose the ratios of upper to lower bounds of A and B are a and b, both finite and at least one. Require c>0.

Reweight by ν_s=π_s p00,s/P00. Then P10/P00=Eν A, P01/P00=Eν B and P11/P00=Eν CAB. Hence

    R ≤ c Eν[AB] / (Eν[A] Eν[B])
      ≤ c (1+√(ab))² / (√a+√b)².

For the second step, divide each odds variable by its lower bound. Write the rescaled variables as 1+(a−1)U and 1+(b−1)V with U,V in [0,1] and means u,v. The ratio without c is bounded above by

    1 + (a−1)(b−1) [min(u,v) − uv] / [(1+(a−1)u)(1+(b−1)v)].

This uses UV≤min(U,V). For u≤v hold u fixed. The factor (1−v)/(1+(b−1)v) decreases in v. Interchange the roles if v≤u. At u=v=t maximize

    F(t) = [1+(ab−1)t] / [(1+(a−1)t)(1+(b−1)t)].

For a,b>1 the derivative has the sign of 1−2t−(ab−1)t². The maximum is at t=1/(1+√(ab)), giving the displayed factor M. Equality requires C=c throughout and U=V taking only zero or one under ν, with high probability t. Indeed E[UV]=E[U]=E[V] forces U(1−V)=V(1−U)=0 almost surely. If either range is one the second ratio is identically one. A single table attains c.

**Sufficiency for any positive full target P with R≤cM.** At the maximizing t use two contexts with odds (A₀,B₀) and (aA₀,bB₀), with

    A₀=(P10/P00)/(1+(a−1)t),  B₀=(P01/P00)/(1+(b−1)t).

Set C=R/M in both. Normalize each (1,A,B,CAB) by its sum Z. Convert back to original mixing weights π_s=ν_s P00 Z_s with ν=(1−t,t). Summing the unnormalized contributions gives the four desired cells, so the π sum to one. The converted weights matter even for independent contexts. For a constant coordinate a single target table suffices if R≤c. This proves sharpness for an upper cap. If C must be exactly one and R≥1, any intermediate ratio up to M is attainable by moving t continuously from zero to its maximizer and using the corresponding scales. No sufficiency for arbitrary fixed marginals in each context is asserted.

**Limits.** Finite odds ranges require positive reference cells and finite positive odds. If only 11 can be zero, the upper proof still works with C=0 there. A pooled zero cell cannot be matched by a mixture of strictly positive tables. Allowing structural zeros with undefined ratios and merely checking p00 p11≤c p10 p01 can destroy the result. Mix pure 00, pure 11 and a uniform table equally. Each determinant vanishes but the pooled ratio is 25. The pure components lack the required odds. In particular a pure 11 component contributes no 00 mass. No such component enters the proof.

## Required range and explicit counterexample

Let H=R/c. For H≤1 no variation is required under a cap. For H>1 the least equal bound a=b=r solves (1+r)²/(4r)=H on r≥1, so r=(√H+√(H−1))². With the other factor unrestricted, **each** range must exceed H. For example E[AB]/(E[A]E[B])≤sup A/E[A]<a for nonconstant A, even if B is unbounded with finite mean. Equality at H is unavailable, but the factor tends to a as b tends to infinity. Thus H is the sharp infimum. At a=b=4 the factor is 25/16. Neither reading fits under c=1 or c=2.

| Reading | c | Minimum equal range, bracket | One-side infimum | Selection h needed at fourfold, bracket |
|---|---:|---:|---:|---:|
| ZL | 1 | 19.18362167–19.18362168 | 7544/1421 | 1.84329051–1.84329052 |
| ZL | 2 | 8.50023087–8.50023088 | 3772/1421 | 1.30340322–1.30340323 |
| IT | 1 | 16.32384318–16.32384319 | 56525/12298 | 1.71511414–1.71511415 |
| IT | 2 | 7.05072219–7.05072220 | 56525/24596 | 1.21276884–1.21276885 |

Here are exact rational counterexamples. Choose the high context with the probability in the second column. Within the chosen context draw y and q independently using its two displayed probabilities. No flag needs to influence the other. The examples use slightly unequal ranges to stay rational.

| Reading | High context π | Low (y,q) | High (y,q) |
|---|---:|---|---|
| ZL | 597627385/1648071096 | 1029/4309, 14753/243779 | 1029/1193, 271919/500945 |
| IT | 840074719/2513961632 | 3354/13469, 54157/1118493 | 3354/3949, 850243/1914579 |

These mix to the four shares above exactly. The corresponding high-context weights **among 00** are only 1/21 and 1/18. The constructions establish compatibility in expectation for one selected occurrence. They do not reconstruct any actual context, line, group law or generative process for complete strings.

## Sensitivity to inclusion

Now posit a **different**, hypothetical source population of nonempty junctions before inclusion. Apply the fourfold caps there. Let s_ij be pooled probabilities of entering the selected population given the flags, all positive with largest/smallest ≤h. Then

    R_selected / R_source = s00 s11 / (s10 s01) ∈ [1/h²,h²].

Equal high retention on the diagonal and equal low retention elsewhere attain the upper end. Reverse them for the lower end. Thus h_min=max(1,√(16R_selected/(25c))). For these tables take source shares proportional to (P00,hP10,hP01,P11) with P now the selected target. At h_min this source is attainable at a=b=4 by the construction above. Retain diagonal cells at rate λ and off-diagonal at λ/h. For overall fraction f retained set λ=f[P00+P11+h(P10+P01)]. Even the larger bracket endpoints give λ<1 for the published retained/nonempty fractions. So those fractions alone do not rule out the distortion. This is an expectation argument with free source shares, without integer or schedule constraints.

Actual eligibility was determined by remainders, role, fold support and ordered novelty. Even without looking at flags for a decision, those features may correlate with them. The retention fraction gives no justified guarantee of cellwise positivity or small h. This calculation neither adjusts the retained table nor estimates selection in E1449.

## Checks and decision

Run [the arithmetic check](../tools/invented_context_ranges.py) with `python -I -B -S tools/invented_context_ranges.py`. It uses only the published support rows and inventions. It verified 3,420 rational mixtures, asymmetric equality at (4,9), constant ranges, both selection extremes, full cell recovery and the zero-cell failure. For R>c it checks the radical inequality by requiring D=c(1+ab)−R(a+b)≥0 and D²≥4(R−c)²ab. Exact rational comparisons bracket each threshold within 10⁻⁸.

Without independent bounds on variation and selection, pooling cannot distinguish direct coupling from changing composition. Even exact incompatibility at fixed bounds would not by itself supply a sampling error rate. No inference about language, copying, a historical mechanism or the strength of an E1109 swap. Leave the predictive decision unchanged.
