# E1912 - Line-by-line switching improves held forecasts and misses two word patterns

## In plain language

We compared two ways of switching between spelling and the
sign before a space. The earlier attempt used training
predictions from models that had already seen those lines.
It chose spelling alone, making the two switching rules
identical. This time the models also excluded the groups
used to choose the switching weight. That procedure used
both rules in every fold. Choosing independently for each
line gave higher probability to the complete recorded
divisions than using one choice for a whole group. It also
beat either single rule. It recovered the average word count
within tolerance. It still produced too many unfamiliar
spellings and too few repeated words at the point estimates.
Next check the score advantage under every combination of
recorded whole-line readings on loci shared by the transcribers.

## Frozen evidence

**NESTED_SEGMENTATION_SHARING_LINE_SCORE_ONLY**, freeze
`6dd23dba9ca3b642cfb30544405082ffc1818284`. The common
probabilities for BEFORE are .61021, .61973, .58857, .54884
and .55641. All five E1911 probabilities were zero. Each
nested weight uses the exact same training roster as E1911,
with its scores now generated after excluding the inner and
outer folds from component fitting. The held components still
fit on four folds, with no changes to target geometry or scores.

| Held complete-group score, bits per recorded word | ZL | IT |
|---|---:|---:|
| LINE | -.70250 | -.73150 |
| GROUP | -.78210 | -.80763 |
| BEFORE | -.81495 | -.89766 |
| SPELL | -1.04044 | -.98295 |

LINE over GROUP gains .07960 [.05865, .10050] and
.07613 [.05242, .10048], with smallest deletions .07633
and .07182. LINE over BEFORE gains .11245 and .16615.
LINE over SPELL gains .33794 and .25145. All six score
criteria pass. Group and line predictions differ only in
how they share the two choices across lines.

| LINE prediction minus recorded | ZL | IT |
|---|---:|---:|
| Mean words per line | -.027 [-.127, .073] | -.066 [-.186, .041] |
| Unfamiliar words, percentage points | +3.35 [2.12, 4.56] | +2.23 [1.19, 3.32] |
| Repeats per 1,000 cross-line pairs | -1.259 [-2.113, -.463] | -1.135 [-1.730, -.640] |

Both sharing designs meet count equivalence. Neither
passes novelty and recurrence equivalence. Neither shows
reliable departure beyond the respective practical margins.
E1910's capacity witness remains feasible and uses a
different choice probability. The change in weight estimates
can also reflect the smaller inner fits. The complete forecast
comparison uses the same information and weights in both
models. It applies to repeatedly studied TRAIN with the
letter strings given. Physical manuscript divisions and
language remain unresolved. This result falls below the
intermediate-breakthrough standard.

## Verification and closure

AUDIT_PASS, maximum difference 6.09e-12. Verified the
twenty inner fitting records, exact E1911 roster hashes,
outer-group weights, geometry, component scores, original
moments and mixed moments. Source journals and output
hashes agree. Producer 103.3 seconds, auditor 123.0,
below 152 MiB. Both exact E008 TRAIN passes closed.
[Protocol](../experiments/E1912_NESTED_SEGMENTATION_SHARING_PROTOCOL.md) |
Closure
