_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can group signs give away the dispersion decision? | 19 December 2026

**They narrow the possibilities but do not decide either rejection in the four invented examples.** The counts alone leave room to reject only the common rule, only the wide mixture, or both. The fourth possibility, rejecting neither, was already absent on these layouts before imposing sign counts. These are support calculations, not probabilities or historical inferences.


## Exact possibilities

Ranges include both endpoints. A comma separates runs. Reject common for J ≥ U and wide for J ≤ L. No cutoff was changed.

| Layout | K | Signs + / − / = | U / L | Distinct J | Reject common only | Reject wide only | Reject both | Neither |
|---|---:|---:|---:|---:|---|---|---|---|
| ZL balanced | 148 | 14 / 0 / 2 | 21 / 37 | 60 | 38–66, 68 | 8–20 | 21–37 | ∅ |
| ZL uneven | 148 | 14 / 0 / 2 | 21 / 38 | 60 | 39–64, 66 | 6–20 | 21–38 | ∅ |
| IT balanced | 532 | 22 / 4 / 0 | 31 / 162 | 289 | 163–316 | 28–30 | 31–162 | ∅ |
| IT uneven | 532 | 22 / 4 / 0 | 30 / 152 | 356 | 153–378, 380 | 24–29 | 30–152 | ∅ |

In balanced IT only three integer values survive in the wide-only region. Counting those values gives no measure of probability. All factors are positive on their supports under each of the three invented laws.

## Verification

For every group compute all possible k with positive conditional mass. Compare k times the sum of the original coefficients to their first moment to classify the sign without rounding. Use the unchanged clipped integer point contribution from the conditional marginals. A group forced even before conditioning contributes its forced overlap and no sign. An originally variable group can become deterministic at fixed K and then contributes its sign but zero points.

Start with bit zero at total zero and three zero counts. For each possible k add its overlap and sign increments to the state, shifting the score bits by its points. Take the union for matching states. Nonnegative increments allow discarding states above any requested count or total. By induction every set bit represents a feasible vector and every feasible vector contributes its bit. The reverse check traverses in reverse order, multiplies all other polynomials directly instead of dividing, computes moments with fractions and stores bits of overlap indexed by score and signs. Both agree including holes.

Run `python -I -B -S tools/invented_sign_disclosure.py`. [Script](../tools/invented_sign_disclosure.py) checked both recurrences against direct enumeration of labeled assignments for 551 small total/sign combinations across eight layouts, including impossible combinations, noninteger means, forced cells and ties. Twenty-one supports had gaps. The script uses only the earlier invented constructors and published cutoffs.

## Why sign disclosure matters

Take four identical four-slot strata, one per group, with two cues and two marks apiece. Each group has overlap weights (1,4,1) at 0,1,2. Given K=4 the labeled mass is 454. The all-one pattern has weight 256, the permutations of (0,1,1,2) weigh 192, and those of (0,0,2,2) weigh 6. Conditional marginal variance is 102/454, so each off-center group scores four points. Scores are 0, 8 and 16. At a 5% inclusive upper cut only 16 rejects. The common-law rejection probability given K is 6/454 = 3/227. Within the sign pattern two positive, two negative and no ties, it is **one**. Recalibrating within that pattern would instead give an upper tail of one at the sole possible score.

This is a selection warning, not a proposal to condition again. A decision chosen after seeing the signs cannot automatically inherit nominal calibration among the chosen cases. Other geometries may reveal more or less than these inventions. The historical power preflight held. No original allocation was tested or reconstructed.
