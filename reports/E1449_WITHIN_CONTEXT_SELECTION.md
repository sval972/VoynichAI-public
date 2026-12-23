# Does selecting a different mix of contexts suffice?

19 December 2026 · **No, under the stated fourfold limits.** Selecting whole contexts alone cannot reproduce the published E1449 shares with either proposed local law. Some preference between flag combinations *within* a context would be needed, or one of the other assumptions must change. The minimum within-context preference can be substantially smaller than the minimum variation of retention fractions after pooling.

This is a calculation for exact proportions in expectation. It uses the [published populations and intervals](E1449_SOURCE_TABLE_LIMITS.md), not individual cases. All historical decisions remain closed.

## What the selector sees

Use the nonempty frame separately for each reading and order cells as neither flag, left y alone, right q alone, both. [E1449](../tools/E1449.py) strips one optional y from the end of the left word and one optional q from the beginning of the right, using [E1444's mask](../tools/E1444.py) through [E1448](../tools/E1448.py). Empty remainders are outside the source table. Among the rest, each exact remainder needs at least three fitting occurrences on its own side in that following-word role. The ordered pair must be absent from fitting in **all** roles. Fits exclude the target physical group's fold. Count thresholds use support, not fitted flag outcomes.

Given both remainders, role, fold and fixed fitting inventory, inclusion is deterministic. In a coarser context, remainders or their eligibility may covary with flags even if the selector never asks for a flag. Positions overlap. A word stripped from the front in one junction is stripped from the back in the next. Its other remainder and its contribution to other folds can change. Even at a single junction, a left remainder ending in y forces y and a right remainder starting in q forces q. Thus strictly positive local tables and the same odds ranges need not survive refining contexts until selection is constant. No bound on the real selector is assumed.

## Two different retention ratios

In a positive source context s write U=p10/p00, V=p01/p00 and p11/p00=cUV, with c fixed at 1 or 2. Both U and V may vary by at most a factor of four across contexts. Let H bound the largest divided by smallest retention probability **within each** context. Allow all four probabilities to be zero together. Let h instead denote the largest divided by smallest of the four **pooled** fractions Sᵢ/Nᵢ for retained and source counts.

For example, pool independent contexts with cell masses (1,1,1,1) and (1,4,4,16), keeping only the first. H=1 but h=17/2. Conversely take equal uniform contexts with retention (1,½,½,1) and (½,1,1,½). H=2 and h=1. The two bounds do not order each other.

Let m_s be the smallest retention in s. Weight each source context by m_s times its original frequency and normalize. With some retained mass, this gives another mixture obeying the original odds limits. By the [sharp range bound](E1449_CONTEXT_RANGE_BOUND.md), its cross-product ratio is at most 25c/16. In unnormalized units each retained cell lies between its reweighted mass and H times that mass. Therefore

    R_selected ≤ H² · 25c/16.

In particular H=1 permits arbitrary changes to the mixture weights and fails for both readings, whose ratios exceed 4.59. With selected counts S=(d,x,b,a), H must reach at least √(16da/(25cxb)) here. This matches the algebraic threshold for *free* pooled source shares, but is a different parameter from h.

## Attainment with the constrained source totals

| Reading | c | Minimum H, down to 9 places | Earlier minimum h, rounded | Constructed source (00,10,01,11) |
|---|---:|---:|---:|---|
| ZL | 1 | 1.843290513 | 2.523435 | (1290,2675,307,723) |
| ZL | 2 | 1.303403221 | 1.475033 | (1965,2000,307,723) |
| IT | 1 | 1.715114142 | 1.935738 | (4243,6000,833,1569) |
| IT | 2 | 1.212768840 | 1.213244 | (5413,5000,663,1569) |

The two minima need not use the same source table. All four proposed witnesses satisfy the separate n, q and joint ranges and dominate S cellwise. S is (492,294,58,184) or (1785,1118,165,475). No joint reconstruction across readings is intended.

Take the exact lower H, u=5Hx/(8d) and v=5Hb/(8d). Use corners (u,v), (4u,v), (u,4v), (4u,4v) in that order. Write each contribution as a 00 mass W times (1,U,V,cUV). For N=(D,X,B,J) put P=X/u, L=B/v, T=J/(cuv). The unique four masses are

    W = (16D−4P−4L+T, −4D+4P+L−T, −4D+P+4L−T, D−P−L+T) / 9.

Normalize each corner row by Z=1+U+V+cUV. The actual context probability is WZ/n. In the reweighted table choose 00 masses M=(4d/5,0,0,d/5). The sum then equals (d,Hx,Hb,a) by the definition of H. In each context retain the diagonal at M/W and the off-diagonal at M/(WH). Every W is strictly greater than its corresponding M. All four selected cells recover exactly.

| Reading, c | W, floored to 4 places | Original mixing probabilities, floored to 6 places | Low-low / high-high diagonal retention, floored |
|---|---|---|---|
| ZL, 1 | 420.9188, 545.5860, 3.8523, 319.6427 | .161603, .465685, .002009, .370700 | .935097 / .307843 |
| ZL, 2 | 1105.7229, 448.6741, 144.7591, 265.8437 | .371079, .306946, .065059, .256914 | .355966 / .370142 |
| IT, 1 | 2455.4561, 399.6394, 222.9947, 1164.9096 | .356717, .128022, .041157, .474102 | .581562 / .306461 |
| IT, 2 | 3357.1612, 705.9773, 349.5254, 1000.3359 | .427799, .180620, .055866, .335713 | .425359 / .335713 |

## If every context must contribute

Here the threshold becomes an **infimum only**. Equality in both stages requires full diagonal preference and no extra off-diagonal retention wherever m_s>0. It further requires exactly the aligned low-low and high-high corners in the reweighted mixture, with 00 proportions 4/5 and 1/5. These fix u,v as above. If every positive-frequency context contributes, the source itself has only those two corners, though its proportions could differ. Both satisfy UV=5vU−4uv. Thus J/c=5vX−4uvD. Each H has nonsquare rational square, so v is irrational while uv is rational. Positive integer X makes the right side irrational, impossible for any admitted integer table. This last obstruction uses the exact integer source requirement.

For any positive slack, retain each formerly dropped context at a small uniform probability δ. Subtract its added expected cell counts from low-low by reducing each low-low retention probability by the corresponding added mass divided by that source cell's mass. Low-low has positive slack on both sides of its probabilities. By continuity, all probabilities remain positive and within the relaxed ratio for sufficiently small δ, while the selected counts stay unchanged. This does not guarantee feasibility for a prescribed nonzero lower bound on δ.

[Exact check](../tools/invented_context_selection.py) runs with `python -I -B -S tools/invented_context_selection.py`. It uses rational pairs in the quadratic field of H, compares signs by squaring only after testing signs, and solves independently for the normalized priors by elimination. It checks both tables, all bounds, the positive perturbation with slack 1/100 and 1/10,000,000, and 18,432 small rational mixtures with and without dropped contexts. No assumption of integral latent counts, observed preferences, sampling significance, physical mechanism or causal interpretation. Close this arithmetic question.
