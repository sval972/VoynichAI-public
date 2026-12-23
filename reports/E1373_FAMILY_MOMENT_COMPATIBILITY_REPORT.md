# E1373 — A trade-off between repeat and substitution rates

4 November 2026, cycle 60 block 3. UNRESOLVED under the group sensitivity rule. Independent audit passed.

## Plain-language account

The shared substitution-family model generated too much within-line repetition at its fixed setting. We asked whether a change in strength alone could match two raw rates at once: identical word pairs and pairs that differ by one substitution. The calculation covers every possible strength of the frozen model without producing new lines or selecting a setting.

In both transcriptions, the strength range that matches literal repeats falls below the range that matches substitutions. On the observed groups, even the best compromise misses at least one rate by more than two events per 1,000 pairs. When whole manuscript groups are resampled, some estimates fall below that margin. The point estimates reveal a trade-off, while the preregistered joint decision remains unresolved.

Next compare the shared-anchor model with a law that can directly couple one pair on a line. Those mechanisms can make different predictions about the mix of exact and near matches while assigning the same overall probability to each word.

## Frozen results

Rates are per 1,000 original projected tail pairs. (t) is the square of the family strength. Each interval contains settings that bring the corresponding expected rate within two of its observed value.

| Quantity | ZL | IT |
|---|---:|---:|
| Observed literal repeats | 8.783 | 9.609 |
| Observed one-substitution pairs | 13.926 | 16.333 |
| (t) compatible with repeats | [.016931, .032190] | [.015966, .028556] |
| (t) compatible with substitutions | [.039483, .060828] | [.040579, .058510] |
| Smallest possible worst mismatch | 2.797 | 3.576 |
| 95% group resampling range for that mismatch | [.709, 5.154] | [1.452, 6.289] |

The projection, known-slot masks, observed tail counts and equal-group weighting match E1372. The sensitivity ranges hold the outside-fold kernels fixed.

## Verification and scope

When both words draw from the shared kernel, they can differ from independent base draws. When only one does, stationarity gives the same pair law as the base. The two expected rates therefore trace a line segment as (t) runs from zero to one. The producer found the minimum using intersections of the signed errors. The auditor verified it by narrowing the tolerance until the strength intervals just overlap. Both checked invented rational moments, all 2,257 original lines, ten kernels and 4,000 group draws.

Six registered passes are closed under freeze `bfb0982852`. The comparison concerns expected raw pair rates. It leaves the generation mismatch for within-line concentration intact and does not select a setting, establish a writing mechanism, or identify a language. The result falls below the intermediate-breakthrough standard.
