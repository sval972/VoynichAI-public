_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Two spellings at line ends depend on how fitting words are sampled


**The ZL point estimates cannot all equal the expectations of the proposed independent-draw model with at most two final spellings per word.** A weighted combination of their differences is at least **0.249025**, above a verified ceiling of **0.240**. IT's combination is about **0.07915**, and an explicit mixture with two spellings reproduces its entire reported vector.


## What the four lookups tell us

[Protocol](../experiments/E1853_EQUAL_ROLE_STOCK_NOVELTY_PROTOCOL.md) · [Report](E1853_EQUAL_ROLE_STOCK_NOVELTY_REPORT.md) · [Role calculation](../tools/E1853.py) · [Absence and group calculations](../tools/E1847.py) · [Underlying strict parser](../tools/E1588.py).

The source chain enforces strict-v1 TRAIN, physical group fold assignment and at least three words. Each witness is separate. Both fitting and evaluation omit initial words. In each of five held folds, form the other four folds' final and body stocks separately at the exact pair of literal EVA and STA1 widths. Fit even on lines without a matched query. Take m equal to the smaller role count capped at 60 and require m ≥ 20. For each eligible final, give equal weight to every same-width noninitial nonfinal occurrence on that line. Keep ties. Weight lines equally within physical group and represented groups equally. The four lookups share these slots and weights.

| Probability of absence | Fit on body | Fit on final |
|---|---:|---:|
| Query body | U | V |
| Query final | W | T |

The code stores T,W,V,U in that order. Write G=T−U for the own gap, Y=V−U for the body reduction, X=W−U and F=W−T for the final reduction. Then X=G+F, crossed gap C=W−V=X−Y, and mixed gap M=(G+C)/2. The mixed comparison assigns either stock with equal odds. It does not concatenate them. Only differences are recoverable from the report. For example, simultaneously shifting all four levels by the same feasible amount changes none of them.

| Witness | Lines / groups | G | F | Y | X derived | C checked | M checked | L=G−Y/2+X/4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL | 197 / 35 | .2320 | .1260 | .1448 | .3580 | .2132 | .2226 | .24910 |
| IT | 538 / 41 | .0973 | .0695 | .1197 | .1668 | .0471 | .0722 | .07915 |

**Rounding.** Use closed half-last-unit errors e=.00005 for each published difference. The five centers respect the identities exactly. Since L=G+C/4−Y/4, the error is at most 1.5e. This is tight as an enclosure, since taking G,C,M up by e and Y,F down by e or reversing all signs is consistent. X alone has error up to 2e. Thus ZL gives [.249025,.249175] and IT [.079075,.079225]. No missing level was set to a measured value.

From the nearest side of the ZL box the excess over the half-space is .009025, or .9025 percentage points. With free coordinates (G,Y,X), the minimum largest absolute edit is .009025/(1+.5+.25) = **.00515714**, attained by equal downward, upward, downward edits respectively. Requiring the same error cap on all five reported contrasts instead gives **.00601667** by the 1.5 bound and its attaining direction. These are distances to this one necessary inequality. Satisfying it alone does not prove attainability.

## Conditional model

Condition on geometry, eligibility, widths, training sizes, m and the averaging scheme. A randomly weighted final and a randomly weighted matched body must then have the same latent word mixture within the stratum. In particular, a line with several body options contributes one average. Equal marginal word frequencies before width selection or differently weighting all controls would not ensure this condition. Allow the fitting probability p to vary by word and stratum, equal in both fitting roles. Our normalized witnesses also make p the query probability. Require one body form, at most two final forms, no output shared between different words even across roles, the same spelling law for fitting and query, and independent identically distributed fitting outcomes within each role independent of the query. Query words need not be identical or independent of one another. Linearity allows shared fits for these expectations, without making measurements independent.

The protocol integrates a uniform subset of m token indices from a realized stock of size N, where a spelling occurs f times. Absence is C(N−f,m)/C(N,m). If the N outcomes are iid conditional on all the stated selection facts, any fixed set of m distinct indices still carries iid outcomes. Averaging over subsets and stocks therefore gives (1−a)^m for per-draw spelling probability a. It also suffices for the selected m draws to have this law. Conditioning further on realized word counts generally destroys it. Width-dependent emission, matching body candidates, word-dependent eligibility, clustered pages and selection by role counts can change either the fitting law or the query weights. A fold exclusion prevents direct self-lookup. It does not prove the conditional model.

Put q=1−r, u=(1−p)^m, a=(1−pr)^m and b=(1−pq)^m. The two final probabilities are r and q. For one latent word,

| Final spellings | U | V | W | T |
|---|---:|---:|---:|---:|
| Body form with probability r | u | a | ru+q | ra+qb |
| Neither is body form | u | 1 | 1 | ra+qb |

Deterministic limits give T=U even for an entirely new final label. For p=0 all four probabilities are one. For genuinely different forms, adding variants may increase T. Splitting one word's final mass need not leave a trace in U. A shared collision can invalidate even deterministic invariance. For instance 60 equally likely words all with the same body spelling and distinct, disjoint final spellings at m=20 give G=(59/60)^20 and L=G−1/4>.240. Swapping the two names of equiprobable words only across roles also invalidates the disjoint lookup formulas.

## Two exact certificates

Both proofs cover every real p,r in the **closed** unit square, both spelling cases and every integer m=20…60. Each conditional component satisfies L≤.240, hence so does every common weighted mixture. No assertion of sharpness is needed.

1. [Bernstein certificate](../tools/two_spellings_bounds.py). Condition on i latent hits in m fitting draws. The binomial probabilities are the Bernstein weights in p. At i=0 all differences vanish. Otherwise G=r q^i+q r^i. In the shared case Y=q^i and X=q. In the disjoint case Y=X=1. Condition further on j defaults among d=m+1 independent spelling tosses. For example r q^i becomes j(d−j) falling i divided by d falling (i+1), where the numerator means j times the falling factorial of d−j. Interchange successes and failures for q r^i. The coefficient for q^i is (d−j) falling i divided by d falling i. This gives exact tensor coefficients after multiplying by d!. Subtract the proposed cap, clear denominators and bisect by repeated midpoint averaging. The code retains only common positive scaling. Every patch is a convex average of its coefficients. All leaf coefficients were nonpositive, with **481 shared and 82 disjoint leaves** across 41 exposures.
2. [Independent secant proof](../tools/check_two_spellings_bounds.py). Direct substitution gives shared L=(r−½)a+qb−(¾−r/4)u+q/4 and disjoint L=ra+qb−¾u−¼. For either function or G, write H=m(m−1). The pure p second derivative is at least −H. The negative u contribution costs at most H, and in the shared case at most ¾H plus an extra ≤H/8 from a when r<½. In r, differentiating the linear coefficients costs at most 4mp and the possible negative a term at most Hp²/2. A function with curvature ≥−D lies at most D times interval length squared divided by eight above its endpoint secant, by adding a convexifying quadratic. Apply in each variable in turn. On a rectangle with widths s,t and right p endpoint h, add Hs²/8+(4mh+Hh²/2)t²/8 to the maximum corner value. Bound the two cases separately using the same error. Integer comparisons certified **139,565 joint rectangles** with no unresolved cells.

Exact coverage counts by exposure. Both implementations also checked the independent own-gap ceilings below. Either stops on uncovered depth, budget or a violating corner. [Examples and arithmetic](../tools/two_spellings_examples.py) enumerate 72 small iid configurations including endpoints and ties, all query outcomes, full three-slot stocks and their subsets. No project studies are imported or executed.

## Constructive mixtures

Each tuple gives (K,10r,weight out of 100,000). A class has K equiprobable distinct words, a private body spelling per word, and its own width pair. Every word retains its body label as a final option with probability r. Divide the remaining mass equally over private alternative forms. In the first three rows all classes have m=60. The last row fixes the numbers of occurrences instead of drawing iid.

| Purpose | Final menu | Four classes | Largest absolute error over the five target contrasts |
|---|---|---|---:|
| IT centers | ≤2 | (75,5,31650) (150,2,19427) (40,10,21025) (5,9,27898) | 0.000000373 |
| ZL centers | ≤3 | (45,1,8418) (35,9,20119) (25,6,53386) (10,5,18077) | 0.000001253 |
| ZL marginal illustration | ≤2 | (30,6,53006) (5,6,6571) (45,7,33461) (15,4,6962) | 0.000001133 |
| ZL fixed-stock centers | ≤2 | (30,7,30617) (20,7,21707) (30,6,37351) (60,5,10325) | 0.000002790 |

For a menu with j nondefault labels, replace qb in T by q(1−pq/j)^m. The bounded search suggested four-class sets, then rational determinants gave strictly positive weights matching the targets exactly. The displayed integer weights are simpler witnesses within rounding. A second calculation indexed every word and averaged no-hit probabilities conditional on its binomial hit count. Both paths agree exactly. The three-spelling witness demonstrates possibility for ZL at the level of expectations, not that any observed word has three spellings.

These are actual normalized class laws. Equal line means in hypothetical equal-sized groups with class counts proportional to the weights can realize them. For example use distinct widths per class and sufficient fitting occurrences in each other fold. This construction does not recover actual width counts, group sizes or inventories.

**Marginal uncertainty.** The third row targets G=.2000 with F=.1260 and Y=.1448, giving C=.1812 and M=.1906. Its own and mixed values are inside ZL's published [.1188,.3437] and [.1096,.3309] even retaining the central reductions. IT's center is already attainable and lies within [.0075,.1760] and [−.0061,.1429]. The published marginal ranges do not supply a simultaneous region or establish that any such vector occurred on a common draw. The original code uses common indices within a witness for 2,000 group resamples and sorted positions 51 and 1,950. The reductions' reported rule passes do not recover their covariance with the gaps. E1853 remains open.

## Why the stock matters

Suppose the role stocks contain the same fixed latent hit count i for the query word, each final spelling chosen independently. At i>0 the conditional hit formulas above apply exactly. In a full stock of 20 equiprobable words appearing once each, U=0, Y=X=q and G=2rq. With r=9/16, **L=49/128=.3828125**. If a single possible hit is sampled with inclusion probability m/N, multiply this value by m/N. The latent counts are fixed, even though the variants are independently assigned.

This is sharp for a shared hit-count distribution. At one hit maximize 2rq−q/4. For r≥½ the shared expression decreases with i. For r<½ and i≥2 discard its negative term to get at most q r²+q/4 ≤ q r/2+q/4 ≤9/32. The disjoint case gives at most 2rq−¼≤¼. These claims concern the same hit law in both roles. Unequal hit distributions need separate accounting.

The last mixture fixes 60 slots in each fitting role in each class, with 60/K occurrences of each word. Its expected vector matches all five published ZL values with **two** spellings. This is a conditional stock example. For a hypothetical held fold, training lines can pair body and final slots of different class widths cyclically, contributing to fitting without producing matched evaluation lines. Independent sets of widths can serve other held folds. No such arrangement is asserted for the released counts.

## E1854, considered separately

[Page protocol](../experiments/E1854_PAGE_BALANCED_ROLE_NOVELTY_PROTOCOL.md) · [Quota and probability code](../tools/E1854.py) · [Decision](E1854_PAGE_BALANCED_ROLE_NOVELTY_REPORT.md). At a paired width, cycle through fitting pages in fixed hash order, one more slot per eligible page each round, up to the smaller role count on each and 60 in total. Require at least 20. Balanced absence multiplies exact probabilities for independent subsets within pages at common quotas. Pooled takes the full stocks on pages with positive quotas and draws m uniformly by role. It need not weight pages identically across roles. Neither law supplies the E1853 four-way comparison.

If probabilities are homogeneous across selected pages and both roles give the stipulated independent draws, G is bounded by **.25618** for all permitted m, **.25241** for m≥51 and **.25203** at 60. Both proofs checked m=20,51,60 directly. For fixed u the factor a is the weighted power mean of 1 and u of order 1/m, with weights q,r. It decreases with m by concavity of the change to a smaller power. So does b. Therefore ra+qb−u at the same u cannot increase, including endpoints.

| Reading | Lines / groups | Pooled G | Balanced G [marginal range] | Pooled minus balanced |
|---|---:|---:|---:|---:|
| ZL | 192 / 34 | .25645 | .25242 [.13737,.37476] | +.00404 |
| IT | 535 / 41 | .09369 | .11194 [.03093,.18838] | −.01825 |

Allowing all three rounded ZL contrasts together gives pooled [.256450,.256455] and balanced [.252415,.252420]. The pooled point is at least .000270 above the homogeneous model ceiling. The balanced value could be attained with smaller m. For r=½, K=14 and m=20 give G=.256040 and K=36 at m=50 gives .252428. Mix with deterministic classes to decrease either gap. If the balanced rounded ZL estimate were an exact expectation under homogeneity, at least 1/754 of the query **weight** would need m≤50 and at least 77/830 would need m<60, by linear interpolation of the ceilings. No quota distribution is assumed. Both IT values individually fall below the ceilings. Homogeneity would give equal pooled and balanced expectations on these same slots. The original paired differences have ranges crossing zero.

For heterogeneous fitting pages, absence after conditioning on quotas becomes a product of (1−pᵢ) raised to page quotas, and similarly with pᵢr or pᵢq. Concentrate each word on one of 60 pages, with two slots in each role per page, each page certain to use its own distinct word. Every page gets one slot. A uniform latent query then encounters exactly one hit. At r=½ balanced G=.5. Pooled sampling encounters zero to two hits and G=299/952. Equal contributions within each page do not restore pooled iid draws. These invented contrasts leave E1854's original residual decision intact.

## A finite measurement can cross the bound

Use one latent word, a fixed body form and fair independent final choices. With one query pair and m=20, U=0. If both final forms occur in the stock, T=V=0 and W is one for an alternate final. Such a final alone gives L=.25. Including both homogeneous-stock cases, the exact crossing probability is **1/2**. The population L is 1/8 + 1/2²¹. Equal widths and deterministic body queries suffice.

For five equal groups in separate folds, each with five such matched lines, every fit has 20 draws. Exact enumeration of the six possible alternate counts per group, weighted by binomial multiplicities, gives **35/2²⁵** for exceeding .240. The 25 line answers reuse overlapping fits. Neither toy has study-level support or gives a tail probability for the published observations.

**Decision.** Retain the mathematical limit for this particular iid explanation of the point vector. Do not infer a minimum historical spelling count. Fresh assessment would need a contrast fixed before answers, jointly weighted role means and group influences, uncertainty accounting for overlapping fits, repeated queries and witness dependence, and evidence on the actual width exposures, quotas, conditioning, collisions and latent comparability. The present range summaries cannot provide those guarantees.

### Prior work and reproducibility

[E1836](E1836_ROLE_NEUTRAL_PAGE_STOCK_REPORT.md) and [E1837](E1837_HELD_ROLE_ALLOCATION_REPORT.md) supplied page inventories. [E1838](E1838_NOVEL_INTERIOR_ROLE_REPORT.md) forecast roles, while [E1839](E1839_NOVEL_TERMINAL_CAPACITY_REPORT.md) and [E1840](E1840_LOCAL_SUFFIX_CAPACITY_REPORT.md) restricted donors or edits. [E1847](E1847_HISTORICAL_FINAL_NOVELTY_REPORT.md) used a common mixed 3,000-token budget. [E1696](E1696_ROLE_ALPHABET_NOVELTY_FACTORIAL_REPORT.md) concerned first-word floors. [E032](E032_FINAL_VARIANT_PREDICTION_REPORT.md) predicts one specific terminal choice. [E1991](E1991_SHARED_EDIT_SEEDS_REPORT.md) and [E1997](E1997_TWO_VARIANT_SEED_CAPACITY_REPORT.md) bounded shared spelling states through exact versus neighboring recurrences. Their constraints are different. See the [exposure review](RESEARCH_REVIEW_20261108_ROLE_EXPOSURE_AND_LINE_COUPLING.md) and [variant review](RESEARCH_REVIEW_20261116_VARIANT_COUNT_AND_LINE_SEPARATION.md). No reuse of E1849 or earlier payloads.

Run the following locally, replacing the bounds in both proof commands successively with 20 20, 21 30, 31 40, 41 50, 51 59 and 60 60. Each prints a checkpoint per exposure. Limits are 30 CPU seconds per batch, 15 for examples, 1,000 proposals per witness. All completed.

    python -I -B -S tools/two_spellings_bounds.py 20 20
    python -I -B -S tools/check_two_spellings_bounds.py 20 20
    python -I -B -S tools/two_spellings_examples.py
