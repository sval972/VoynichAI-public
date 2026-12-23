# The 10% exclusion survives every permitted insertion of omitted recorded words

Even the longest permitted mixture of the two readings requires at least **3,041 literal exceptions against a budget of 2,759**, or **3,533 compound exceptions against 2,471**. This follows from the released E2400 permissive certificates, unchanged. The statement assumes complete omitted words are inserted at existing breaks and every agreed word keeps its original signs and boundaries. It puts no limit on physical damage, changes inside agreed words, or a different reading of the ink.

## Reusing the original proof

Let N be the original observed count, U the added count, R retained observed signs, and D charged observed exceptions. Even if all U additions belong to a cycle and are retained, half of the longer stream requires at least T = max(0, ceil((N+U)/2) − U) observed retained signs. Independent initial phases at existing breaks and unseen partners already grant the observed model every state a completed reading could require. The observed deletions alone must fit the entire budget B = floor((N+U)/10).

The verified option inequalities imply **60D + P ≥ 24R** after summing over disjoint classes. P is the sum of all sign prices. It is 88,740 for the literal certificate and 30,000 for compound. Hence D ≥ max(0, ceil((24T − P)/60)). This implication does not require a new optimization at T. The original lower-certificate SHA-256 values are `f8b55da5cb3aacccfcec29b63f538d94fde0cc2e7c31760040da267b4d6d790b` and `2cf504901ac49f5a9b03bad3be6bf479838de83ce61e984d7db877d96bf8d91f`, respectively. Both producer and independent replay copies matched the published pins. At U=0 the formula reproduces the released 3,541 and 3,988. Certificate index · [Insertion proof and documentary limits](CYCLIC_MISSING_INTERVAL_BOUND.md)

| Reading restored | U | T | Certified minimum D | 10% budget B |
|---|---:|---:|---:|---:|
| Literal IT | 1,375 | 11,860 | 3,265 | 2,647 |
| Literal ZL | 1,378 | 11,859 | 3,265 | 2,647 |
| Literal, upper allowance for a per-rank mixture | 2,500 | 11,298 | 3,041 | 2,759 |
| Compound IT | 1,266 | 10,586 | 3,735 | 2,370 |
| Compound ZL | 1,263 | 10,588 | 3,736 | 2,370 |
| Compound, upper allowance for a per-rank mixture | 2,276 | 10,081 | 3,533 | 2,471 |

**Where this proof runs out.** In literal units the last excluded U is 3,434 (2,854 required versus 2,852 allowed). At 3,435 the bounds meet at 2,853. In compound units the last excluded U is 5,813 (2,826 versus 2,825). At 5,814 both are 2,825. T never increases and B never decreases, so exclusion cannot return at a larger U under this certificate. Equality supplies no construction. Binary search with integer ceilings and an independent arithmetic replay using exact rational rounding and the inequality 60B < 24T − P agreed at every integer through N. This retrospective corollary closes the omitted-word question for the enrolled frame. [Reproducer using published metadata and duals only](../tools/cyclic_missing_cost_corollary.py)
