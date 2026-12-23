# Which retention differences could reconcile the earlier junction totals?

19 December 2026 · **The source totals raise all four minimum factors.** With independent choices in each context and at most fourfold variation in each conditional odds range, the largest empirical fraction retained in a flag cell must be at least **2.5234 times** the smallest in ZL and **1.9357 times** in IT. The previous calculation with freely chosen source shares gave 1.8433 and 1.7151. Feasible tables still exist. We have no evidence that such differences in retention are impossible.

This is retrospective arithmetic on published TRAIN counts. No individual observations, archived outcomes or reconstructed cases enter. The two readings share writing. Their bounds are separate.

## Which populations coincide?

[Agreement E1444](E1444_CROSS_WITNESS_YQ_REPORT.md), [complement E1445](E1445_AGREEMENT_COMPLEMENT_YQ_REPORT.md) and [recombination E1449](E1449_RECOMBINED_BOUNDARY_COUPLING_REPORT.md) use the same original E1165 TRAIN frames. The link is documentary, conditional on the earlier audited pass and version identities. No fresh hash or case linkage was attempted.

* [E1444 mask and prepare](../tools/E1444.py) retain equal-count, same-locus, same-index within-line junctions with identical nonempty remaining words in both readings. One optional left terminal y and one optional right initial q are stripped. [E1445 train, complement and analyze](../tools/E1445.py) reproduce the agreement identities, remove exactly those accepted indices in each native line, then apply the same nonempty requirement to every other native junction. The complement includes missing-witness and different-count cases. Only after that does the support filter apply. The code asserts exhaustion including empties.
* [E1449 prepare and analyze](../tools/E1449.py) use the very same mask via [E1448](../tools/E1448.py). Familiarity and ordered-pair novelty come **after** defining the nonempty frame. All three frame routes go through [E1416](../tools/E1416.py), [E1411](../tools/E1411.py) and [E1404 frame_path](../tools/E1404.py). Different SECOND/LAST priority cannot change this partition. Original lines have at least three words and the flags precede role scoring.
* [E1109](E1109_Q_PREFIX_REPORT.md) reads strict native E030 TRAIN records for these witnesses, checks membership and takes all noninitial EVA slots from tokens ([runner](../tools/run_E1109.py), [collect](../src/statistics/q_prefix_conditioning.py)). No empty right remainder occurred. [E1120 **v2**](E1120_BOUNDARY_MASK_REPORT.md), the executed version, uses those same view, split, record, token and native membership definitions and evaluates all folds ([runner](../tools/run_E1120_v2.py), [prepare_lines and stream_cuts](../src/statistics/boundary_masks.py)). It preserves all 682 ZL and 1,575 IT lines. Its v1 cost stop cannot supply this bridge.
* [E1121](../tools/run_E1121.py) carries stream and cuts. [E1122](../tools/run_E1122.py) checks parent identity, stream and cuts and saves the original evaluation cuts separately from predictions. [E1124 records](../tools/E1124_inputs.py) retrieves those original cuts for [E1134 inputs](../tools/E1134_inputs.py). [E1134 frame](../src/statistics/crossline_ordinal.py) restores all literal slots from the cuts before filtering cross-line edges. [Full-line reconstruction](../src/statistics/full_line_carry.py) orders slots by original index, including lines without an admitted edge. [E1165](../tools/E1165_work.py) preserves 2,257 lines and 19,933 words, hence 17,676 junctions. This chain supports carrying **both** original flag definitions through to the frame before the second empty-remainder exclusion. Equal counts alone would not.

The resulting bounds use every unsupported complement observation either way. Empty cases must have lost their left remainder under the common-frame assumption. That identifies y there but leaves q unknown. Remove between zero and all the empty cases from the original joint count.

| Reading | Agreement (q) | Complement, supported (q) | Unsupported | Nonempty n | Possible q total Q | Full joint minus 0…empties gives A |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 3,909 (770) | 1,086, 1,007 (181) | 79 | 4,995 | 951–1,030 | 728 minus 0…5 = 723–728 |
| IT | 3,909 (770) | 8,736, 8,017 (1,309) | 719 | 12,645 | 2,079–2,798 | 1,600 minus 0…31 = 1,569–1,600 |

Each Q interval starts at agreement plus supported q. The original agreement flags coincide across witnesses, but there is no assumed alignment of the remainders in the complement. These are marginal bounds per witness. No simultaneous attainability across witnesses is claimed.

## Integer identified set

Use cell order (00,10,01,11), y first. The retained table S=(d,x,b,a) is (492,294,58,184) or (1785,1118,165,475) [as derived previously](E1449_CONTEXT_RANGE_BOUND.md). For each integer Q,A in the table above write T=n−Q and B=Q−A. All possibilities under just these constraints have

    N = (T−X, X, B, A),   B≥b, A≥a, x≤X≤T−d, X integer.
    R = (T−X) A / (X B).

These formulas give the full finite set, which need not fill the real interval between extrema. R decreases with X. For a ceiling U impose X≥ceil(AT/(A+UB)). For a floor L impose X≤floor(AT/(A+LB)). Skip empty intervals.

The ratio h of the largest to smallest retained fractions Sᵢ/Nᵢ is also max(Nᵢ/Sᵢ) divided by min(Nᵢ/Sᵢ). Two terms are fixed. The other two, (T−X)/d and X/x, coincide at X*=Tx/(d+x). Moving toward X* shrinks their maximum and raises their minimum, so cannot increase h even with the fixed terms. Check the two adjacent integers clipped to the feasible interval. Enumerate Q and A. The preselection table at each minimum below is a **constructed witness** under this relaxation, never an observed table.

| Reading | Source R ceiling | Exact source R extrema | Minimum h | Witness N | Witness R |
|---|---|---|---:|---|---:|
| ZL | none | 355716/1066211 … 65000/1561 | 14306/11193 ≈ 1.278120 | (2488,1486,293,728) | 4.160019 |
| ZL | 25/16 | 355716/1066211 … 25/16 | 195488/77469 ≈ 2.523435 | (1581,2384,307,723) | 1.561800 |
| ZL | 25/8 | 355716/1066211 … 25/8 | 52256/35427 ≈ 1.475033 | (2261,1704,307,723) | 3.124862 |
| IT | none | 2800665/9908198 … 7558400/267761 | 76475/71552 ≈ 1.068803 | (6426,4025,594,1600) | 4.300395 |
| IT | 25/16 | 2800665/9908198 … 25/16 | 98651/50963 ≈ 1.935738 | (4633,5614,829,1569) | 1.561918 |
| IT | 25/8 | 2800665/9908198 … 25/8 | 4010895/3305926 ≈ 1.213244 | (5914,4494,663,1574) | 3.124204 |

For a cap c on the within-context cross-product ratio and at most fourfold conditional odds variation on both sides, the sharp ceiling is 25c/16. Relative to unconstrained source shares, c=1 changes the ZL and IT bounds from 1.843291 and 1.715114 to 2.523435 and 1.935738. At c=2 the change is from 1.303403 and 1.212769 to 1.475033 and 1.213244. Even the small IT difference is strict in exact arithmetic. A free table optimized for distortion alone ignores the available counts. For example, at the ZL independence minimum the witness requires every unsupported complement to start with q and all five empties to be joint. This illustrates the optimism of the bounds.

## Which mixture restrictions suffice?

With only an upper cap c, R≤c is feasible in a single context with that table. Between c and 25c/16, the previous positive two-context construction suffices. A cap of one allows negative association within context. It does **not** impose independence. For a fixed local ratio exactly c, complementing the second flag changes each local ratio to 1/c and the two conditional odds to c times the first and the reciprocal of the second. Both range factors are preserved. Thus 16c/25≤R≤25c/16 is necessary and sufficient. This excludes some low ratios allowed by a cap alone. The smallest integer-table ratios with exact independence are 26466/41353 for ZL and 16/25 for IT. With local ratio exactly two, both minima are 32/25. The upper endpoints and all four restricted h minima above stay unchanged.

To reproduce a full positive witness table with fixed local c, first complement if R<c and invert c accordingly. For H=R/c in [1,25/16], weight the high context by 1/5 **within cell 00**. Choose high-to-low odds ratios 4 and v=(8H−5)/(5−2H) in [1,4]. The ratio of the product moment to the product of means is 5(1+v)/(2(4+v))=H. Fix the two low odds at 5N10/(8N00) and 5N01/((4+v)N00). For each context normalize (1,u,w,cuw) by its sum Z, using the corresponding odds u,w. The original mixing weights are the 00 weights times Z N00/n. Undo any complement. All four cells recover exactly, including both unrestricted conditional marginals of the target table. Finally, a hypothetical filter with cell probabilities Sᵢ/Nᵢ reproduces S in expectation. Its design need not resemble the actual deterministic novelty rule.

## Verification and decision

[Check](../tools/invented_source_bounds.py) with `python -I -B -S tools/invented_source_bounds.py`. Direct integer enumeration and the optimizer agreed in 3,600 tiny cases including 966 infeasible ones. A second feasibility check works in D=N00. It intersects integer intervals for every cell floor and ratio restriction. To improve a proposed h=u/v strictly, every ordered pair i,k would have to satisfy v Nᵢ Sₖ ≤ u Nₖ Sᵢ−1. These are linear in D. The check finds no better point, excludes any ratio beyond either reported extreme and verifies attainment. It also reconstructs the positive mixtures with exact rational arithmetic.

The published marginals disallow the earlier **minimum** distortion under the specified exact share constraints. More uneven selection still suffices arithmetically. Realized fractions need not equal individual retention probabilities. The constraints ignore latent word identities, schedules, dependence and any unmeasured joint margins. They give no sampling probability or evidence of direct influence. Preserve the E1449 unresolved predictive verdict and all earlier decisions.
