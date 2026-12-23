_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Would seeing the entire stripped word be enough?


**Park the proposed two-reading, separate-test comparison at this scale.** Even a reader who sees the hidden source class and can choose the preceding ending before every word cannot reach 80% power on the smaller allocation at size 5%. Granting ZL every word as a transition still gives ceilings of **75.825% and 78.298%** in the two directions. IT can support high power for a particular ideal design. This says nothing about the actual effect size, the power of tests using visible marks or the historical origin of a word.

## A more informative experiment

[E1720](E1720_COMPLETE_WORD_BOUNDARY_ODDS_REPORT.md) reports ZL TRAIN summaries .142546 for mark frequency and .130472 for a preceding-ending rate difference. These only motivate scale. The following parameters were fixed as inventions. Different averaging, roles, populations and ending frequencies prevent treating them as fitted rates.

Fix line starts, layouts, external weights, and at each role the same two distributions F₀ and F₁ of nonempty bases starting without q under both hypotheses. Let C be source class, Q the actual mark and Y the preceding ending flag. The unchanged reference draws C with probability m=.14 of 1, draws a base from its class, then sets Q=C.

* Whole-word reweighting W changes the class probability to a₀=.075 or a₁=.205 according to Y, with Q=C. The stripped distribution is F₀+aᵧ(F₁−F₀).
* Addition A uses the reference half the time. Otherwise draw a fresh class at rate m and its base as before, then mark independently with probability 2aᵧ−m, respectively .01 and .27. Both are legal. In total Q has probability (m+2aᵧ−m)/2=aᵧ. C still has probability m, including when its value differs from the mark. The stripped distribution is F₀+m(F₁−F₀) under either Y.

At each step an observer chooses Y and receives a fresh C from the applicable Bernoulli law. To reproduce the actual experiment, choose the supplied first ending, use common independent randomness to draw the role-specific base given C, then take the next Y from that base, resetting at line breaks. Prefixing q never changes the ending. Induction reproduces the entire joint law of Y and the remainders under either hypothesis, even when the classes overlap or determine the endings. The observer can run any remainder-based decision on the result, preserving both size and power. Choosing Y freely from past information only enlarges the possibilities. The reduction uses sequential simulation, not conditioning on the eventual Y vector.

This comparison requires the same conditional base sampler and ancillary information under both hypotheses, and a fixed observation budget. It permits fixed training directions, data processing of the observed remainders and auxiliary randomness common in law. It does not grant the actual Q, mark-dependent strata, original marked lengths, pair identities that reveal marks, selection on unavailable information, refits with extra test outcomes or additional informative starts. For example, with disjoint class supports Q≠C is impossible under W and possible under A. Even identical marginal mark rates cannot justify granting that signal. An agreement screen involving a second reading needs its own joint model. A conditional power claim **given** a selected outcome or a rare configuration also needs a separate size calculation.

## Certified adaptive limits

For alternative P, null N and a randomized rejection decision φ with E_N φ ≤ .05,

    E_P φ ≤ .15 + sup_policy (E_P φ − 3 E_N φ).

The supremum includes the design and final decision without a size constraint. At prior weight x on P let Vₜ(x) maximize x E_P φ − 3(1−x) E_N φ with t draws left. Then

    V₀(x) = max(4x−3,0)
    Vₜ(x) = max_y ∑ⱼ (uⱼ+vⱼ) Vₜ₋₁(uⱼ/(uⱼ+vⱼ))
    uⱼ = x P(C=j | y),    vⱼ = (1−x) N(C=j | y).

Each branch can use its own best continuation. A zero-mass branch contributes zero. At equal priors double the value to undo the weighting. The terminal decision can take the better endpoint because its payoff is linear. Randomly mixing actions, policies or independent seeds likewise cannot exceed the best payoff for this unconstrained objective. This reasoning still covers size-constrained randomized tests via the inequality above. It does not assert that the bound is attained.

For every fixed policy the value is affine in x. Optimizing over all history policies gives a convex function, so each chord bounds the function **above**. This applies to the true values even if rounded estimates lose convexity. On the 2,048-interval grid, replace both endpoints by upper bounds, interpolate and use nonnegative branch weights. Maximization preserves the inequality. For index i let U=i times the alternative probability numerator, V=(2048−i) times the null numerator, both over 200. With s=U+V and 2048U=ks+r, the branch numerator is (s−r)h[k]+r h[k+1] for stored integers h in units of 2⁻⁵². Divide the sum by 2048×200 and round **up**. The terminal grid is exact. Each step adds at most one unit beyond the exact chord calculation since branch weights sum to one. The final excess over that calculation is at most 2t units. This bounds numerical rounding only. Neither the interpolation gap nor the slack from the fixed multiplier three is subtracted.

[Published size table](FIXED_STRING_LOCAL_PROPOSAL.md). The [parser](../src/corpus/ivtff.py) takes the complete line, the [layout](../tools/campaign_development_layout.py) counts its strict array and the [writer](../tools/actual_line_roster.py) preserves that total. [E1112](../tools/run_E1112.py) supplies index zero. On the separate development allocation this leaves 124−23=101 ZL and 471−75=396 IT slots. The 124 sensitivity deliberately overcounts. No validation outcomes, new credit, common-address requirement or pooling of readings.

| ZL transitions | Null → alternative | Exact upper certificate | Power ceiling rounded up |
|---:|---|---:|---:|
|101|A → W|3836288326710613 / 5629499534213120|68.147%|
|101|W → A|7995467319777481 / 11258999068426240|71.015%|
|124|A → W|1067138383806147 / 1407374883553280|75.825%|
|124|W → A|8815569224082991 / 11258999068426240|78.298%|

### An achievable comparison for the ideal reader

Fix floor(n/2) zeros and the rest ones for Y, chosen in advance. The two counts i,j of class 1 are independent binomials. For their product probability use the ratio P/N. Reject above the boundary atom's ratio, randomize at equality to fill exactly .05 under N. Ordering by that ratio gives maximal power for this fixed design by exchanging equal null mass. The atom specifies the exact threshold, with decimal displays rounded.

| n | Null → alternative | i,j | Ratio | Randomization | Power |
|---:|---|---|---:|---:|---:|
|101|A → W|6,13|4.188410|.676362|.608106|
|101|W → A|6,7|3.771322|.885034|.625525|
|124|A → W|5,11|3.384697|.179446|.687302|
|124|W → A|9,12|3.030842|.478260|.701719|
|396|A → W|21,32|.348888|.836397|.986693|
|396|W → A|18,32|.354148|.908537|.986016|

The balanced design controls Y and observes C. Its attained power need not be achievable from written bases or an uncontrolled ending sequence. The ZL upper bounds already fail the criterion independently in each direction. Uniform 80% performance at that size is impossible for any class including this exact contrast with the stated information.

## What projecting or collapsing can change

For a fixed external direction D on bases, the population contrast at a given role is the difference of conditional expectations of D(base) at Y=1 versus Y=0. Under A it is zero. Under W it is

    (a₁−a₀) ⟨D, F₁−F₀⟩.

The squared norm interpretation requires D equal to the receiving difference. If receiving roles r have unequal mixes wᵧᵣ between Y states, let μᵧᵣ be their conditional means. The pooled contrast adds ∑ᵣ(w₁ᵣ−w₀ᵣ)μ₀ᵣ to ∑ᵣ w₁ᵣ(μ₁ᵣ−μ₀ᵣ). Even an addition null can acquire a composition effect. These are fixed-input or population identities. A random ratio of sample counts need not be unbiased along a line. For example, start at Y=0 with two transitions and fair, independent remainders ab and ay. Requiring both Y cells to appear forces the first remainder to be ay. The next is still fair. With D(ay)=1 and D(ab)=−1 the expected observed contrast is −1 instead of zero.

**Drift and the cost of reducing a word to its first sign.** On the invented bases ab, ay, ac let D=(−1,1,0). If F₀ splits equally between ab and ay and F₁ is all ac, W changes the distribution but projects to zero. For F₀ all ay, F₁ all ab, the answer is −.26. Exchanging the two gives +.26. In every case the stripped first sign is constant. A whole base can therefore reveal a contrast completely lost at the opening, yet fail under a misaligned external direction.

**Repeats under a true addition null.** Take F₀ all ab and F₁ all ay. For each Y take three independent slots with the same supplied predecessor in that cell. The occurrence share of ay averages .14 in each. Enumerate the draws, computing each retained fraction *before* averaging.

* Collapsing each distinct pair of predecessor and full current spelling once gives expected ay shares .1870424472 and .1751594488. The same base can survive twice, marked and plain. The expected difference for D is −3713437/156250000, though the underlying stripped distribution never changes. This operation uses extra mark information.
* Collapsing just the remainders once gives the same share 11459/62500 on both sides. For k independent draws the expectation here is [1−(1−m)^k+m^k]/2, by splitting into all ab, all ay and mixed bags. With one versus three draws this alone creates a difference from .14. Such a transformation uses only remainder data, so the information ceiling still applies to an unconditional size-controlled test. The occurrence-based null mean does not automatically carry over.

## What prior evidence covers

* [E1248](E1248_Q_LINE_MARGIN_REPORT.md) moved marks at fixed line and page/base/role margins. Only 62/163 slots belonged to score-variable components in ZL/IT. The preceding-ending result fixes each remainder, so cannot measure the proposed shift.
* [E1429](E1429_STRIPPED_BASE_Q_SIDE_REPORT.md) supplied exact stripped spellings to predict q counts. The lexical gains were .063746/.091618 bits per additional line and side gains remained. This predicts in the opposite direction, without estimating a frozen direction's receiving contrast.
* [E1430](E1430_DISJOINT_Q_SIDE_PANELS_REPORT.md) separated bases and lines, keeping 1,491/3,958 targets. It compared shared versus separate side states for mark counts, with both ranges crossing zero. There was no transported direction on the distribution of the bases themselves.
* [E1721](E1721_PAIR_LOCAL_BOUNDARY_REPORT.md) compared fresh reversible-pair mass preservation against a broader adjustment in a complete-word forecast. Only 2,392/4,318 and 5,717/11,101 targets qualified for the pair restriction. GLOBAL led by .007398/.009663 bits overall, below its margin. This did not test the proposed projection. None of the four supplies a missing receiving grade.

## Reproduction

Run in the repository root with Python and assertions enabled.

* `python -I -B -S tools/remainder_class_power.py` checks all action trees through depth three, all terminal labelings through depth two, endpoints, prior weights between grid points, upward bounds and balanced likelihood sorting.
* `python -I -B -S tools/remainder_class_audit.py` reverses the grid coordinate, carries exact common denominators without rounding and independently checks all six fixed designs by thresholding individual sequence probabilities without sorting. Both ZL ceilings in each direction passed the exact rounding-error check.
* `python -I -B -S tools/remainder_projection_checks.py` compares simulated class and full marked laws after marginalization for 324 short sequence probabilities including overlapping supports, varying roles, both starts and resets. It checks the projection and repeat counterexamples by rational enumeration.

Only published totals, static conventions and inventions were used. No hypotheses, evidence releases, study closures or allowances change.
