# E699 — Conservative probability bounds for missing spaces

## Plain-language explanation

**Question.** How can we compare extremely small probabilities without rounding
errors making a wrong candidate look conclusively better?

**Approach.** The evaluator keeps a lower and upper bound around each probability.
It rounds lower bounds down and upper bounds up, and keeps a separate scale
factor so long strings do not underflow. It declares one candidate better only
when their bounds are clearly separated. Overlapping bounds remain unresolved.

**Findings.** All18,432 tested intervals contain the exact answers. All7,469
strict comparisons are correct;4,819 comparisons remain unresolved. Fixed
long-string checks also contain independently calculated exact values.

**Limits.** This qualifies arithmetic, not a language model or a decipherment.
An unresolved comparison is not a tie, and an accurate probability calculation
can still favor wrong text. No real manuscript passage was evaluated here.

**Next step.** Use these bounds in a prospective known-source check of a model
that considers possible word breaks, before investing in another key search.

## Scope and arithmetic

[Protocol](../experiments/E699_SCALED_INTERVAL_BOUNDARY_PROTOCOL.md).
The probability model and admissible missing-space renderings are unchanged
from E698. Each interval is integerlower/integerupper times a common power of2.
Positive rational multiplications round outward, additions are exact, and common
rescaling preserves containment. Starting at exact1 and propagating through EOS
therefore contains the final probability by induction. No floating comparison.

Strict comparison aligns binary exponents exactly. A lower bound above the
other upper bound provesGT; an upper below the other lower provesLT. All other
cases returnUNRESOLVED_OVERLAP, even equal exact point intervals. No automatic
precision increase or uniqueness claim is made.

## Qualification and independent verification

Twenty-seven fixtures pass, including rounding, normalization, exact dyadic
values, Unicode, errors, very different exponents and overlapping/touching bounds.
All1,024 frozen E698 synthetic cases are reused explicitly as finite arithmetic
questions, not new blind data. Original, reversed and cyclically shifted letter
strings are evaluated at fixed8/16/32/64/128/256-bit precisions.

| Check | Count |
|---|---:|
| Probability intervals | 18,432 |
| Pair comparisons | 12,288 |
| Proved less than | 3,736 |
| Proved greater than | 3,733 |
| Unresolved overlap | 4,819 |
| Wrong strict certificates | 0 |

Every interval contains the exact probability obtained by independently listing
all space placements. The saved-output auditor imports no producer interval,
DP or prior implementation. It checks the questions against frozen E698 inputs,
recalculates exact values, verifies each endpoint comparison and preserves every
overlap. Overlaps include genuine equal scores; their presence is not an error.

Twelve fixed uniform checks cover lengths64/4,096 at all six precisions. Exact
formula5^(n−1)/2^(4n) is checked independently against the producer formulation
p^(n+1)(1+p)^(n−1), p=1/4. Large formula integers are bound by bitlengths and binary
hashes instead of lossy floating values or oversized decimal serialization.
All bounds contain the exact formula values. Mantissas use at mostP+1bits,
allowing an outward-rounding carry. No performance benchmark is claimed.

Qualification,
independent audit,
fixed long bounds.
All questions, models, intervals and comparison certificates are retained.

All guards physically clean. No actual-source training or key search, native/
protected text, new data, GPU, Azure, image, external contact, publication or
reset. Exact/bounded model preference remains separate from correct reading.
