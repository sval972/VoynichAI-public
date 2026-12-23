# E1227 — The exact decoder recovers fewer than half of recorded line masks

## Plain language

The position-aware model had given the recorded spacing more probability.
Here we asked how often its most probable complete spacing agrees with
the record. Both models got the same grouped glyph stream and first
word. Neither received the tail word count or tail spaces. The decoder
checked all legal counts and found the exact best and runner-up pattern.

The position-aware model recovered more complete masks in both raw
totals. When physical groups were weighted equally, the gain cleared
the preset rule in IT and fell short in ZL. The joint comparison missed.
Both models recovered fewer than half of the recorded masks. The next
test will check whether the probabilistic advantage survives without
supplying the first word.

## Frozen outcome

Freeze `8cf66ecc7c`, `MISSED`, independent `AUDIT_PASS`.
Equal-group AGE_SEP improvement in unique exact recovery was 0.27
percentage points in ZL [−3.71, 3.76] and 2.41 in IT [.39, 4.59].
The gate required more than 2 points with a positive lower bound
in both views. Pooled gains were 3.28 and 1.98 points.

| Witness and model | Exact mask | Exact count | Ambiguous maximum | False / missed cuts on unique paths |
| --- | ---: | ---: | ---: | ---: |
| ZL POOLED_FULL, 670 lines | 281 | 355 | 0 | 411 / 297 |
| ZL AGE_SEP, 670 lines | 303 | 379 | 0 | 371 / 291 |
| IT POOLED_FULL, 1,467 lines | 547 | 734 | 3 | 998 / 847 |
| IT AGE_SEP, 1,467 lines | 576 | 775 | 1 | 926 / 819 |

False and missed cut totals omit ambiguous paths and therefore have
slightly different denominators in IT. The decoder maximizes the marginal
posterior of each line separately, with its count posterior informed by
the whole leaf. It does not choose a joint configuration of all lines.
All recorded masks above the E1226 majority threshold reproduced the
unique maximum. This outcome concerns annotated TRAIN spacing with
grouped glyphs and the first word supplied. It does not establish
physical segmentation or a decipherment.

Three source-free checks passed. The reverse lattice verified all
count coefficients, top paths and runner-up probabilities. Producer
23.73 s, auditor 27.74 s. Four exact derived TRAIN frame passes and
sixteen numeric passes closed. See the
[protocol](../experiments/E1227_HIDDEN_COUNT_MAP_SEGMENTATION_PROTOCOL.md),
results and closure.
