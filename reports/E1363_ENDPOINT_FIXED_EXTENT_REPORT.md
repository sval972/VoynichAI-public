# E1363 — Endpoint placement accounts for most of the local length effect

4 November 2026, cycle 58 block 3. UNRESOLVED. Independent audit passed.

## Plain-language account

Earlier work found that neighboring lines tend to be closer in glyph count than randomly ordered lines from the same run. We asked how much of that difference remains when the first and last lines stay in place and only the interior lines are shuffled.

Keeping the endpoints fixed accounts for about 84% of the original difference in ZL and 70% in IT. A smaller effect remains in both views. Only IT exceeds the preset half-glyph threshold, so the joint decision is unresolved. The contribution from pairs with both lines in the interior is close to zero in ZL and positive in IT.

A verified run can end because of an annotation, a geometry gap or an ineligible line. The test fixes endpoint positions without treating them as confirmed paragraph boundaries. Next check whether existing TRAIN metadata can distinguish explicit terminal marks from other reasons a run ends.

## Results

Equal-group means and paired 95% bootstrap ranges in glyphs per original link. A positive difference indicates closer actual neighbors.

| Quantity | ZL | IT |
|---|---:|---:|
| Difference from full shuffle | +.841802 [.409926, 1.355630] | +2.067311 [1.721341, 2.414667] |
| Change due to fixing endpoints | +.711060 [.268181, 1.240980] | +1.448458 [1.102800, 1.788114] |
| Remaining difference | +.130742 [.009118, .314414] | +.618853 [.379781, .912538] |
| Interior-to-interior contribution | +.002188 [−.009072, .013254] | +.345719 [.172827, .587377] |

The original 226 ZL and 1,213 IT links remain in the denominator. The support gate passed with 54 links in 10 ZL groups and 975 in 38 IT groups from runs with changeable interior lengths. The difference in support limits direct comparisons between the two estimates.

## Verification and scope

The producer used direct pair sums and the auditor used sorted prefix sums. Both checked the endpoint-conditioned expectation against exhaustive permutations of invented runs and verified the exact decomposition for each run. All 2,257 line identities, 1,439 view-specific links and original E1361 contributions were preserved. The two numeric archive passes are closed under freeze `9c10be454a`.

The estimates locate the effect under a conditional shuffle on reused TRAIN data. They do not identify the physical cause of endpoint placement, imply that interior order is exchangeable, or establish a reading. The result falls below the intermediate-breakthrough standard.
