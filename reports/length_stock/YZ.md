# Y–Z · Can the proposed five points arise mechanically?

**Yes, even on the fixed admitted graph.** One common rule depending only on distance from the nearest row end has expected short-minus-long differences above .05 for both editions, also after removing gathering 20. This is an existence proof using masked lengths and locations. No division frequency was observed or fitted.

## Y · Which rows enter?

[Code and tests](../../tools/length_filter.py) · Exact fractions. Let n=m−1 internal offsets in m letters, each independently divided with probability p and q=1−p. At least two divisions are needed. The denominator of conditional probability is 1−qⁿ−npqⁿ⁻¹. A split center needs at least one other split, so the numerator is p(1−qⁿ⁻¹). Short rows can be preferentially split at the center simply because otherwise they would not be retained.

Expected difference after this filter. Each entry compares m against m+8 then m+16 at the same underlying rate.

|m|.05|.10|.20|.30|
|---:|---:|---:|---:|---:|
|12|.074030 / .103416|.068609 / .093321|.049217 / .060156|.025995 / .028441|
|20|.029386 / .044725|.024712 / .035827|.010939 / .013450|.002446 / .002649|
|32|.011695 / .018954|.007714 / .011534|.001182 / .001434|.000056 / .000061|
|44|.005852 / .009773|.002703 / .004056|.000115 / .000138|.000001 / .000001|

With heterogeneous independent rates, let a and b be the probabilities of zero or one division at **other** offsets. These equal the product of other no-cut probabilities and that product times the sum of their odds. Then use p(1−a)/(1−a−(1−p)b). A separate recurrence sends probability mass to the next state indexed by other-cut count and center bit. Its outputs equal the formula and, through m=14, exhaustive enumeration. For an invented middle context at .20 with outer three offsets each .25 and other internal rates 1/12, the m=12 differences become .03504 and .05279. The receipt includes all 16 combinations for each law.

Requiring two divisions elsewhere, or using only letters, leaves p under independence when inclusion is possible. A center can then switch between join and definite split without changing this admission. Under ordinary strict admission, exactly one other cut allows only a split. With zero others neither passes and with two or more both pass. Parser tests on invented rows in both alphabets preserve rejection under lacunae, nonprose title class and spacing uncertainty (including a comma elsewhere). Changing a certain cut into a doubtful one can change the quality class even with enough other cuts. No blanket invariance applies to changes in letters, placement, alternatives, drawings or other cuts. If a fair latent coin sets the center and two other bits together, selecting two other cuts makes the center certainly split. Conditioning on other locations does not solve dependence.

## Z · A common positional curve

Exact maxima and attaining curves · [Calculation and independent checks](../../tools/length_position.py). For each eligible endpoint let c count letters on its left. Compare nearest distance min(c,m−c), retaining every integer from four through the maximum, and separately proportional bands floor(10c/m) numbered 0…9. Rebuild Q weights under each omission. Let S and L be the two weighted histograms, and d=S−L. For the same conditional division probability f at a given position in either role the expected contrast equals the sum of d times f. This holds with arbitrary correlations among choices at different sites.

* Unrestricted probabilities in [0,1] attain half the sum of absolute differences, by assigning one on positive d only.
* For a nondecreasing curve, write its increments as nonnegative masses totaling at most one. Each increment contributes its size times the corresponding suffix sum of d. Put the full mass on the best positive suffix. Evaluate both signs using complements to cover nonincreasing curves and absolute values.
* With increments at most .02, fill the 50 most beneficial suffixes at .02 each, stopping if none remain beneficial. This attains the linear upper bound by exchange. A second calculation optimizes by grid height and predecessor using a 51-level recurrence. Integer steps suffice because the greedy optimum is on that lattice. Tiny exhaustive binary and increment grids agree, including a binding total budget.

|Distance and population|Unrestricted|Monotone|Monotone, step ≤.02|Common-support only, same three bounds|
|---|---:|---:|---:|---|
|Nearest, IT|.18106|.17804|.06758|.17119 / .16761 / .06125|
|Nearest, ZL|.17572|.16756|.06296|.16667 / .15808 / .05690|
|Nearest, IT outside 20|.24871|.24871|.07906|.24269 / .24269 / .07396|
|Nearest, ZL outside 20|.26467|.25988|.07842|.24673 / .24302 / .06798|
|Tenths, IT|.06564|.04816|.00501|unchanged|
|Tenths, ZL|.08349|.05573|.00435|unchanged|
|Tenths, IT outside 20|.09211|.08206|.00758|unchanged|
|Tenths, ZL outside 20|.09548|.05985|.00486|unchanged|

For the last column, restrict each role histogram to positions occupied in both roles and renormalize that histogram separately. This diagnostic does not delete pairs or redefine the offer set. For nearest distance it keeps 100% of short mass and 98.25%, 98.27%, 98.74%, 96.48% of long mass respectively. Off-support positions contribute 0 to each displayed unrestricted and monotone maximizing curve. For the capped curves their signed contributions are −.00698, −.00715, −.00483 and −.01766. All tenths overlap. The nearest-end vulnerability survives removing unsupported positions.

**One curve suffices for all four nearest-distance cases.** Start at one at distance four, fall .02 per letter except for flat steps from 52 to 53 and 53 to 54, then reach zero at 56. The four saved maximizing vectors coincide on their shared domains. Even replacing that curve with .10 + .80 times itself, bounded between .10 and .90 with steps ≤.016, yields +.05406 IT and +.05037 ZL, and +.06325 and +.06273 outside gathering 20. This construction can retain three tokens by always dividing at untested offsets one and two. It needs no dependence on row length given position. It demonstrates possible **expected** bias at the operational screen. It does not predict the actual divisions, full joint call probability, other omissions or sampling uncertainty.

Verification from root uses `python -I -B -S tools/length_filter.py check` and `python -I -B -S tools/length_position.py check`. The original Q admission and denominators stay frozen.
