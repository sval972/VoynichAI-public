# Accurate assigned pairs can coexist with many missing or false links

22 December 2026 • [Frozen M–N](MN.md) at f7c913493d • 560 per-book method records • receipt. Forty independent paired books per regime. No condition was removed. No real geometry.

Both rules worked on the easy cases. Neither was reliable when independent text blocks looked continuous, or when trajectories crossed. **End both methods without promotion.** No adaptation or physical comparison.

|Regime, local / ordered|Latent|Visible|Hits|Wrong|Missed visible|Precision %|Recovery of all %|Books with errors /40|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Easy, both|398|398|398|0|0|100|100|0|
|Steep, both|400|400|392|6|8|98.49|98.00|6|
|Missing, local|400|217|211|15|6|93.36|52.75|12|
|Missing, ordered|400|217|210|16|7|92.92|52.50|13|
|Blocks, local|245|245|234|149|11|61.10|95.51|40|
|Blocks, ordered|245|245|233|150|12|60.84|95.10|40|
|Multiple, local|1368|1368|1233|38|135|97.01|90.13|23|
|Multiple, ordered|1368|1368|1286|48|82|96.40|94.01|23|
|Cross, both|413|413|170|239|243|41.56|41.16|40|
|Erased, both|406|406|165|0|241|100|40.64|0|

Counts pool opportunities for description, with paired comparisons on identical books. Wrong means a wrong accepted link. Missing hides at least one endpoint of 183 links. Among the 217 still visible, recovery was 97.24% / 96.77%. In the erased case abstaining on twins protects the precision denominator, with no such protection for recovery. Ordered matching recovered 53 more multiple-obstacle links at the expense of ten more wrong links. A forced optimal link can still join the wrong trajectories.

|Condition|Accepted with some unsupported end, local / ordered|Negative ends used / available, local and ordered|Abstentions in facing ends, local / ordered|
|---|---:|---:|---:|
|Easy|0 / 0|0 of 0 each|0 / 0|
|Steep|6 / 6|6 of 80 each|84 / 84|
|Missing|15 / 16|25 and 26 of 229|211 / 211|
|Blocks|149 / 150|287 and 288 of 358|82 / 82|
|Multiple|10 / 7|10 and 7 of 80|274 / 148|
|Cross|0 / 0|0 of 0 each|8 / 8|
|Erased|0 / 0|0 of 0 each|482 / 482|

No out-of-pool ends used. In crossing layouts an endpoint can have a true partner despite being paired incorrectly. Unused ends include correct abstentions. The independent signed-incidence table reconstructed link counts in each case. Reflection with transposed identities, translation, scaling and scrambling passed. Changing hidden labels left the visible prediction fixed. A brute enumerator checked 21,304 matrices through 3×3 including ties and 729 error assignments under the sufficient condition. These are checks on the implementation, never evidence that the manuscript satisfies the geometry assumptions.

Held stage spent, 2.45 seconds and 110,449 output bytes. Only `python -I -B -S tools/graphic_challenge.py test` and `python -I -B -S tools/graphic_challenge.py audit` for restart.
