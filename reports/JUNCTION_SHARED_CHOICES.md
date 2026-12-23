# How much sharing could change the junction result?

20 December 2026 · Retrospective TRAIN arithmetic. **In IT, sharing a single random choice across up to three spelling strata still leaves at most a 0.176% chance of reaching the reported total. In ZL the one-in-a-hundred conclusion holds for independent strata, but this argument leaves sharing even in pairs open.** In neither reading do published observations establish a limit of three. Fixing line totals in a different study changes the question. There the doubled law gives a chance of at least 6.93% in ZL.

These statements require specific conditional models. A stratum consists of slots on one page with the same spelling after removing one optional initial q and the same position class. The outcome counts placements of q after a word ending in y. Across strata, one hidden choice might affect several decisions. That could change the chance of an unusually large total even if the separate local rules were all correct.

## What the published summaries permit

[Protocol](../experiments/E1109_Q_PREFIX_PROTOCOL.md), [collector](../src/statistics/q_prefix_conditioning.py), [runner](../tools/run_E1109.py), [audit](../tools/audit_E1109.py) and [TRAIN report](E1109_Q_PREFIX_REPORT.md) agree on the unit. Each noninitial occurrence contributes once. SECOND precedes LAST, otherwise INTERIOR. Lines have at least three words. There were no empty bases. Keep every layout, stratum, preceding-ending indicator and stratum q total fixed. Keep deterministic shifts. Use the pooled count within one transcription, without averaging groups or combining transcriptions.

| Reading | All slots | Variable slots / strata / physical groups | Count | Uniform mean | Excess d | log₂ doubled/uniform B |
|---|---:|---:|---:|---:|---:|---:|
| ZL |5,000|420 / 94 / 16|728|685.159295|42.840705|33.943611|
| IT |12,676|1,598 / 273 / 26|1,600|1467.221130|132.778870|102.495824|

The old comparison favored doubling over a uniform allocation. The [earlier adequacy proof](JUNCTION_ODDS_ADEQUACY.md) bounds the doubled-law tail under independence or a restriction on all swaps *given the entire exterior*. Here allow that stronger restriction to fail. Marginal probabilities below are conditional on the fixed design and margins, without conditioning on other strata's outcomes.

## Conditional sharing bound

A stratum with n positions, y preceding cues and m marks has uniform count weights C(y,x)C(n−y,m−x). The doubled reference multiplies by 2^x and normalizes. Require **every upper tail** of each actual stratum overlap Xᵢ to be bounded by that reference. A marginal slot odds ratio cannot substitute. With four slots, two cues and two marks, assign both marks to cues or both to noncues with equal probability. Every slot gets probability one half, yet the chance of two hits is 1/2 against the doubled 4/13.

After conditioning, suppose the Xᵢ are functions of independent sources, each source entering at most k functions. Each function may depend on many sources. This is a read-k family. Independent blocks of at most k strata suffice by taking the entire block as a source. Shared inputs can instead form a connected chain of any length.

For nonnegative functions Fᵢ, integrate one source holding all others fixed. At most k factors involve it. Apply Hölder with exponent k to each of those, padding with constants one. Replace each affected factor by (E_source Fᵢ^k)^(1/k), leaving the others unchanged. No new dependence on any remaining source is introduced. Repeating on the product measure gives

    E ∏ Fᵢ ≤ ∏ (E Fᵢ^k)^(1/k).

Separately, a dependency graph in which disjoint nonadjacent vertex sets are independent gives this inequality with k colors. Apply Hölder to the k products by color. Within each color mutual independence factors its kth moment. Pairwise uncorrelated or even pairwise independent vertices do not suffice. A read-two triangle can have three pairwise dependencies, requiring three colors.

Let μᵢ be the uniform means. Take Fᵢ=(3/2)^((Xᵢ−μᵢ)/k). Stochastic domination bounds each kth moment by the doubled reference moment. Under the independent uniform reference let H(r)=log E₁[r^(Σ(Xᵢ−μᵢ))]. Markov gives

    Pr(Σ Xᵢ ≥ Σ μᵢ + d) ≤ exp((H(3)−H(2)−d log(3/2))/k).

Thus the **exponential upper bound**, not the exact independent tail, may be raised to 1/k. The test variable's exponent must be divided by k before applying Hölder. The all-exterior inequality from the previous proof instead controls sequential conditionals and needs no sharing restriction. Here even the elementary duplicated-choice examples can violate that inequality.

## Finite support improves the decision

The [factorization](JUNCTION_ODDS_ADEQUACY.md) applies to the independent reference alone. Each stratum contributes a shift plus a sum of normalized Bernoulli factors with 0<p<1. Their number is the count width min(y,m,n−y,n−m), at most n/2. Denote the total by W. With natural logs,

    f(p) = log(1+p) − p log 2
    g(p) = log((1+2p)/(1+p)) − p log(3/2)
    Σ f = H(2) = (d−B) log 2,     Σ g = H(3)−H(2).

The audit's independent_measure convolves positive weights on consecutive integer intervals and restores deterministic offsets. Its mass_points increment uses len(oracle['distribution']) for **one whole view** at a time, outside the group loop. Each length is W+1. The report certifies identical variable tables across the two symbol conventions per reading. The changed deterministic IT cell cannot alter width. Thus 1,132 = 2(W_ZL+1)+2(W_IT+1), giving W_ZL+W_IT=564. This is arithmetic about support, without combining evidence. The maximum f is −log(log 2)−1+log 2 at 1/log 2−1. Even with rounding, Σ f requires at least 104 and 352 factors respectively. Intersecting with 210 and 799 from slot counts gives **104–210 ZL and 354–460 IT**. No group distribution is needed.

For g ≤ a f + b use b≥0 and bound Σg by aH(2) + b W_max. The derivative of g−af times (1+p)(1+2p) is

    1−a(1+2p) + (a log 2−log(3/2))(1+p)(1+2p).

This is an upward quadratic for the rows below. It is positive at zero and at the bracket's left, negative at its right. Its second zero could only be a minimum. Both endpoint values of g−af are zero. Bound the maximum in the bracket by taking log(1+2p) and the positive linear term at the upper endpoint, subtracting (1+a)log(1+p) at the lower. The following upper intercepts pass rational checks.

| Width ceiling | a | First derivative zero bracket | b |
|---|---:|---|---:|
|210|1.586|.11606914–.11606915|.005312|
|799|1.627|.10127660–.10127661|.004171|
|460|1.32|.21147243–.21147244|.015411|

[Exact check](../tools/junction_shared_bound.py) allows ±.000002 each on d and B as before. Use upper d and lower B for H(2), lower d in the negative term. Bound log by the positive atanh series through degree 47 with a geometric remainder. Round the negative log up before using the reciprocal of a lower exponential sum through degree 95. These are **upper bounds on probabilities**, rounded up, at unchanged tilt point 3.

| Reading and constraint | k=1 | k=2 | k=3 |
|---|---:|---:|---:|
|ZL earlier exponential|.004419631031|.066480305587|.164107591393|
|ZL finite|.001542993651|.039280957862|.115554814920|
|IT earlier exponential|.000001911977|.001382742387|.012411592755|
|IT slots only|.000000079077|.000281206100|.004292231698|
|IT finite with audit|.000000005381|.000073350154|.001752268632|

IT clears 1% at three even without the mass-point refinement. The ZL gap is real for this relaxation. Even 104 equal factors with p between .40 and .41 can match Σf by continuity. Throughout that interval 104g−d log(3/2)>−9, whose half-exponent gives more than .01. Thus no affine ceiling using just Σf and this upper count can certify k=2 there. This example is only a relaxed factor collection. It does not show that the actual fixed-margin tables admit such factors or that any actual shared-choice law attains a 1% tail.

## Exact checks and failures of the assumptions

[Independent checks](../tools/check_junction_sharing.py) evaluated every threshold of the small constructions, recomputed the calculus by high-precision quadratic roots, and checked the difference between conditioning schemes.

* Six two-slot strata with one cue and one mark each, local hit probability 2/3. Duplicate each independent choice k times. For k=1,2,3,6 the all-hit probabilities are 64/729, 8/27, 4/9 and 2/3. The corresponding bounds are (8/9)^(6/k). A single source across arbitrarily many strata keeps probability 2/3.
* Take independent uniform digits 0,1,2. Each neighboring pair scores one if its sum is ≤2. In a six-edge chain the chance of all hits is 353/2187, below the read-two bound (8/9)^3. Alternate edges are independent. On a triangle the all-hit probability is 11/27. Each adjacent pair has joint success 14/27, exceeding 4/9. A second check uses multilevel counts with weights 1,8,4.
* With a uniform eight-bit vector, count one success for each nonzero binary linear form equal to zero, arithmetic modulo two. Any two forms are independent and each succeeds with probability 1/2. All 255 succeed with probability 1/256, larger than even (8/9)^(255/3). Grouping such pairwise independent variables as though mutually independent fails.
* Start with twelve independent fair bits Uᵢ on a cycle. In stratum i mark the cue by Uᵢ and the other slot by 1−Uᵢ₊₁. Each input enters just two tables. Conditioning on one mark per table forces all bits equal. Each overlap remains fair but the all-hit chance 1/2 exceeds (8/9)^6. Physical locality before conditioning is insufficient.

## Fixed line totals change the answer

[E1248](E1248_Q_LINE_MARGIN_REPORT.md) uses [E1165 TRAIN frames](../experiments/E1248_Q_LINE_MARGIN_PROTOCOL.md) with inherited grouped-alphabet restrictions. [Projection](../tools/E1240.py) pairs consecutive words. The [comparison](../tools/E1248.py) holds q totals for lines and spelling/role cells, removes forced vertices, admits components only within both 50,000-choice caps and convolves variable score counts. It omits 12 / 108 lines under inherited rules and 1 / 8 over-cap components. Of 4,917 / 11,766 slots, 62 / 163 are in 14 / 17 score-variable components across 8 / 11 groups. There were 26 / 62 hits. These are different denominators.

For uniform multiplicities cₓ, the line-switch likelihood ratio at t is L(t)=2^t Σcₓ/Σcₓ2^x. It is also the ratio of score masses. Therefore the doubled inclusive tail is at least L(t) times the uniform inclusive tail. No factorization is needed. The [two EVA views](../tools/E1180_io.py) each contribute upper and lower inclusive tails to [Holm](../src/statistics/q_prefix_conditioning.py). Each raw upper is at most its adjusted value. Each raw lower is at least one minus its upper. Both uppers therefore precede both lowers. The smaller adjusted upper, IT, is four times its raw value. The larger, ZL, is strictly larger and hence three times its raw value. The rounding intervals are disjoint and neither is saturated.

Allow a full last printed unit on each input. For ZL the lower bound exceeds (.007246−.000001)×28.73/3 = **.06938295** because 2^4.845>28.73 using the reported 4.846 bits. For IT it exceeds (.00003606−.00000001)×409/4 = **.0036861125** using 8.679 bits. IT alone is undecided by this lower bound. **Both cannot have a doubled tail ≤1% here.** Even dividing both by four would settle the joint question. Stop there. This neither confirms a doubled law nor attributes the earlier excess to line effects.

The checks enumerate 9,014 margin, cue and score cases including parallel edges, 625 Holm tuples with ties, and a six-edge alternating cycle with all margins one. The two perfect matchings have scores zero and three under alternating cues. The polynomial 1+z³ has gaps and nonreal roots. Transferring the first proof to those components would be invalid.

## What sharing would have to mean physically

The relevant number is how many **different variable stratum overlaps** one independent input can change with everything else fixed after conditioning. It is not the number of tokens, lines, phrase matches or graph neighbors. Read-k is a sufficient representation of a probability law. A physical description with large fan-out need not exclude a different representation with small k.

* In [E1109](E1109_Q_PREFIX_REPORT.md) a word can be a target and the next slot's predecessor. Its optional initial does not change its ending on these nonempty bases. Thus overlap of successive words alone need not transmit a random initial. A latent spelling or segmentation decision that also changes the last unit would instead challenge the fixed cues or the post-conditioning law.
* If a source can change labels **on just one line** of n words, preserving every stratum total needs two changed slots per affected stratum, with unlike cues for a change in overlap. SECOND and LAST occur only once each. Only INTERIOR can contribute, for at most floor((n−3)/2) distinct affected overlaps. This argument fails for compensating changes on other lines. Even in the strict one-line interpretation, one possible invented line alternates unique cue words with four different targets, then repeats the targets after new noncue words. Flanking tokens keep them interior. One bit chooses either all four cue slots or all four noncue slots. Each target has one mark, the line total stays fixed and no adjacent pair repeats. With success probability 2/3 each marginal is exactly doubled. Splitting the two blocks across two lines also preserves the four stratum totals, with compensating changes across lines. Alternatively four independent choices on the same positions can give the identical visible realization.
* [E1587](E1587_PHRASE_ORIENTATION_REPORT.md) counted 46 ZL and 220 IT same-order occurrence matches, under [a narrower definition](PHRASE_DELETION_BOUND.md) excluding first junctions and identical words. A fixed repeated pair within a page can put its second word in INTERIOR or LAST here. That gives at most two internal target strata. A change confined to marks among identical internal junctions cannot change their overlap totals at fixed margins since the cue is identical. A mechanism coordinating both initials can also involve the first member's SECOND and INTERIOR roles. The invented pair occurs at positions 2–3 and 3–4 of four-word lines. With compensating alternatives on other lines, all four overlaps can move together. A longer phrase, variation in the copied expression or a schedule reused elsewhere need not obey even that ceiling. Removing specified repeats leaves [a positive ZL excess](GROUP_PHRASE_DECISION.md), a descriptive property which does not prove independence.
* If influence including compensation stays within a physical group, the largest published shares of variable occurrences (22.62% of 420 and 15.08% of 1,598) admit only 95 and 241 respectively even allowing one last displayed percentage unit either way. Every variable stratum belongs to a single group and needs at least two slots. This yields coarse ceilings of **47 and 120**, far above three. Without physical confinement there are 94 and 273 variable strata in total. No corresponding bound of two or three follows from group, page or slot totals.

[E1110](E1110_LOCAL_Q_JOINT_REPORT.md) fixed the local cue counts themselves, then found no robust extra line concentration. [E1249](E1249_Q_FLANK_DIRECTION_REPORT.md) tested preceding versus following cues with terminal flank contributions zero and left robust asymmetry unresolved. [E1250](E1250_Q_RETENTION_REPORT.md) examined cross-line agreements conditional on both neighborhood flags. Its specified retention tilt did not win. None certifies a dependency graph, mutual independence within colors or the marginal count law here.

**Decision.** The IT calculation rules out a ≥1% upper-tail probability for the stated class through three. ZL remains open beyond one. What is missing is evidence of which variable strata a single choice could change, including linked compensations, and a reason the independent inputs and marginal domination survive the fixed margins. Even exact word positions alone could not establish that. No inference about writing history, language or meanings follows. Both parked designs stay parked.

Reproduce with `python -I -B -S tools/junction_shared_bound.py` and `python -I -B -S tools/check_junction_sharing.py`. No earlier result files, native records, group identities or held data were used. This analysis changes no earlier verdict.
