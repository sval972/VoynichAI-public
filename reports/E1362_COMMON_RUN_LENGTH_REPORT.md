# E1362 — The witness gap nearly disappears on the same runs

4 November 2026, cycle 58 block 2. SMALL_COMMON_GAP. Independent audit passed.

## Plain-language account

The previous test found that neighboring Voynich lines are closer in length than shuffled lines from the same runs. The result was stronger in IT, which had many more verified links than ZL. We asked whether the transcriptions still gave different answers when both used the very same links and runs.

They gave nearly the same answer. On 224 common links, the measured difference in neighboring-line similarity was about 0.005 glyphs per link between IT and ZL. Both show about 0.83 glyphs of similarity beyond the shuffle reference. The original gap of 1.23 glyphs largely disappears on the common panel. This indicates that the two sets of included runs matter to the comparison. It does not tell us what ZL would have recorded on links available only in IT.

Next test whether the order effect can be explained by the lengths of lines at the ends of a run. A model that only treats the endpoints differently predicts exchangeability for the other lines.

## Frozen comparison

Equal-group means in glyphs per link and paired 95% group bootstrap ranges. Positive similarity means the actual neighbors are closer than the exchangeable reference.

| Measure | Estimate |
|---|---:|
| Common ZL similarity | +.830908 [.391019, 1.367891] |
| Common IT similarity | +.835854 [.395935, 1.378774] |
| Common IT minus ZL | +.004947 [−.003937, .017761] |
| Original IT minus ZL at unequal coverage | +1.225509 |
| Original-to-common change in the gap | +1.220562 |

The paired interval lies entirely inside the frozen ±.5 margin. There were 679 shared loci, of which 375 belonged to the 151 common runs with edges. The 224 edges cover 35 physical groups. Both support gates passed. The accounting is exact and includes the change to the reference as runs are split or omitted. E1361's original joint decision remains unresolved.

## Verification and limits

The producer constructed runs by intersecting verified edges. The auditor split ZL runs at edges missing from the IT successor map and used a separate exact pair-distance calculation. Both reproduced the full E1361 contributions and kept both source indices at common loci. A synthetic expected difference was corrected from 20/5 to 22/5 before the freeze and before any archive pass. The correction is recorded in the registration. The two numeric archive passes are closed under freeze `4602515e3a`.

The related transcriptions are compared on reused TRAIN lines. The result supports a small difference on this common panel and leaves the missing counterparts, physical cause and language unresolved. It falls below the intermediate-breakthrough standard.
