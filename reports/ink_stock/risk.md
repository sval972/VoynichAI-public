# N · How many independent errors would matter?

22 December 2026 · [IT opportunities](README.md) · [Exact checks](../../tools/ink_risk.py) · Every case. **No error guarantee presently exists.** These are sensitivity bounds, using invented margins on the address graph. The example packings are mathematical certificates and have not been selected for testing.

## Four allocations

Give every split site invented coordinate 1 and every joined site 0. Every pair initially wins. An arbitrary wrong site can flip all incident signs by shifting its value by two in the adverse direction. The same choices can be made simultaneously, including when both ends are wrong. Missing sites erase the same incident union. Thus the upper losses below are attainable. Reflect signs for gains. For shared additive bias of either sign, pairs inside the block cancel, so count crossings in one direction at a time. A common shift is a narrower model than loss of a block. The examples use an unscaled difference. No claim about common additive effects after a nonlinear normalization.

|Certificate|Pairs / strings|Largest losses with 1, 2, 3 wrong sites|One gathering missing / shifted|One hand missing / shifted|
|---|---:|---:|---:|---:|
|Sheet disjoint|20 / 19|1, 2, 3|6 / 5|16 / 8|
|Sheet and string disjoint|20 / 20|1, 2, 3|6 / 5|14 / 5|
|Repack after losing gathering 20, distinct strings|15 / 15|1, 2, 3|4 / 4|13 / 3|
|Repack after losing gathering 13, distinct strings|16 / 16|1, 2, 3|6 / 3|13 / 4|
|All offers, shared sites|530 / 151|71, 97, 118|377 / 139|396 / 132|

Use maximum incident unions over combinations, with complete search pruned only by the sum of remaining live degrees. Small exhaustive cases agree. Signed crossing maxima also agree with directly perturbing every invented margin. During development an unassigned hand broke sorting. Preserve unknown as a distinct sensitivity block (60 affected offers, one in each packing), never as a proven common hand. The maxima reported for signed shifts are achievable for named metadata codes. The implementation also required exact fraction serialization before evidence was saved.

For all 530 offers, one, two or three missing sheets can erase 181, 256 or 313 pairs. A shared anchor repeated 71 times facing constant references can produce 71 wins from one fair coin. The probability is then 1/2 rather than 2^−71. These are bounds on raw descriptive fractions. The graph supplies no calibrated null for all 530. With only a bound b on contaminated sites, the number of correct wins lies between the recorded wins minus the union bound and the recorded wins plus that bound, clipped at 0 and 530. This width can shrink if one knows which signs are vulnerable. The all-win construction attains the adverse lower extreme. Even disjoint edges can share a workshop, calling rule, orientation error or gathering.

## Fixed versus disappearing signs

For n independent uncontaminated fair signs let k(n) be the [inclusive .05 cutoff](README.md). With up to b arbitrary errors, a win count w guarantees the same conclusion for every correction exactly when w≥k(n)+b. This is also the smallest monotone threshold protecting against an adversary who can convert b fair losses into wins. With b premeasurement exclusions, a variable-denominator rule instead needs n−b≥14 and w≥k(n−b)+b to survive loss of *any* b winners. If only the surviving w is observed, compare that w directly to k(n−b) under independent eligibility. Known ties or unaveraged disagreements stay in eligible n. Above two disagreements stop regardless. Neither withholding nor reallocation is innocuous after seeing direction.

For example 12 wins in 16 just qualify. One wrong localization can reduce that to 11 and one withheld winning pair leaves only 11/15 against a cutoff of 12. A 15-pair allocation survives losing only one eligibility before falling under 14. At .8 independent win probability the chance of having enough wins to tolerate zero through three arbitrary reversals falls from .798 to .598, .352 and .141 at n=16 and from .804 to .630, .411 and .206 at n=20. All seven sizes and cutoffs are in the receipt. The bound is for robustness of the recorded signs to correction. Further adversarial damage can lower the chance of satisfying a conservative rule.

The [selection calculation](plan.md) also describes legibility selection. Suppose underlying wins and losses are equally common, but their widths make .9 of wins and .5 of losses clear. No editor label is consulted. Among accepted signs 9/14 are wins. A defensible mask must precede any geometric cue or its selection effects must be bounded externally. Counting every unresolved sign against a win reduces optimistic selection while reducing sensitivity. It does not cure direction-linked eligibility.

## Validation before any transfer

Minimum independent checks required to reject an error probability at least e by the one-sided inclusive .05 lower binomial tail, at the indicated number of observed failures. Entries are total checks. Subtract failures for successes.

|e|0 failures|1|2|
|---|---:|---:|---:|
|1%|299|473|628|
|2%|149|236|313|
|5%|59|93|124|
|10%|29|46|61|

At zero failures use the ceiling of log(.05)/log(1−e). For the others invert the finite sum from zero to the observed failures. Integer checks at n and n−1 establish minimality. These are fixed-size rules. Repeatedly checking for success as observations accrue invalidates the guarantee without sequential correction. Even 40 independent flawless books imply a one-sided upper limit of 1−.05^(1/40), about 7.22%. If all observations within a hand are perfectly coupled, 300 checks on ten independent hands can behave like ten draws, with upper limit 25.9%. A reference frame with 99% easy hands and 1% hard can average 1% error given perfect performance on easy and complete failure on hard. A 50/50 target mixture then has 50% error.

A confidence limit e on a transferable marginal error rate is not a hard count b. For n pairs with two locations each, expected bad endpoints are at most 2ne. Without further dependence assumptions the probability of more than b is at most min(1,2ne/(b+1)) by Markov. If endpoint errors are independently bounded, use the binomial upper tail with 2n trials instead. To obtain a joint error budget one must allocate separate allowances to validation error, exceeding b, and the fair-sign tail. Spending .05 three times does not yield .05 overall. No transfer assumption, approved reference, independent signs or validation sample has been established.
