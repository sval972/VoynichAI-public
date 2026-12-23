# E1374 — One coupled pair captures some of the line-wide predictive gain

4 November 2026, cycle 60 block 4. UNRESOLVED. Independent audit passed.

## Plain-language account

The line-wide family model predicted observed words better than independent draws, but generated too many repeats. We tested two alternatives that can link at most one pair on a line. The direct law draws one word from a substitution neighborhood of the other. The bridged law draws both words through the original shared family. Both keep the same chance of selecting a pair and the same overall probabilities for individual words.

Both one-pair models predicted lines better than independent draws. Neither decisively beat the original line-wide family. They predicted literal-repeat rates close to the manuscript, but still predicted too few one-substitution pairs. The next question is whether the allowed number of linked pairs limits both rates, or whether one pair could suffice with a different stationary substitution rule.

## Frozen predictive results

Equal-group means and paired 95% group bootstrap ranges, in bits per original tail slot.

| Contrast | ZL | IT |
|---|---:|---:|
| Direct minus redraw | +.030765 [.006568, .060155] | +.035243 [.018542, .051597] |
| Bridged minus redraw | +.038954 [.014130, .068948] | +.042509 [.026143, .058961] |
| Direct minus line-wide edit | −.002655 [−.020572, .010758] | +.004695 [−.010176, .016936] |
| Bridged minus line-wide edit | +.005534 [−.010944, .015994] | +.011960 [−.002562, .022968] |
| Direct minus bridged | −.008188 [−.015534, −.002721] | −.007265 [−.011549, −.003586] |

Bridged scores above direct in both views, with a mean advantage below the frozen .01-bit margin. Neither model passes its full rule. All 2,257 projected lines remain in the comparison.

## Expected raw pair rates

Equal-group rates per 1,000 original tail pairs. These are analytic expectations.

| Corpus or law | ZL repeats | ZL substitutions | IT repeats | IT substitutions |
|---|---:|---:|---:|---:|
| Observed | 8.783 | 13.926 | 9.609 | 16.333 |
| Direct | 9.508 | 10.481 | 10.703 | 10.811 |
| Bridged | 9.104 | 9.353 | 9.737 | 10.333 |

Both fixed sparse laws are within two events per 1,000 for literal repeats and miss that margin for substitutions in both views. They retain the original projected tail counts and known-slot positions.

## Verification and limits

The producer computed the bridged pair probability with two successive kernel transitions and counted pairs by word multiplicity. The auditor integrated both draws over their shared anchor and enumerated ordered pairs. Both verified normalization and unchanged word marginals on invented data, then matched the line and group results. The eight registered passes are closed under freeze `7b15fbbb8c`. E1371's original tie-count audit failure remains recorded.

These are proper scores for projected tails, with unknown spellings hidden and line lengths supplied. The moment diagnostics do not establish generated concentration, a copying direction, a writing process or language. This is below the intermediate-breakthrough standard.
