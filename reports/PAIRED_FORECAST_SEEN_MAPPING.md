# Correcting only the mappings seen in the prefix | 14 December 2026

Supplying the generating values of the **prefix-seen handles alone** cleared the 20-fold forecast rule in both views on all eight exposed passages. The correct language was supplied in this diagnostic. For handles absent from the prefix, the forecast averaged over the same permissible completions as the fitted reader. Giving it the remaining true values increased some likelihoods but cleared no additional passage.

| Criterion met in both views | Guizot | Sallust |
|---|---:|---:|
| Original reader including admission | 3/4 | 2/4 |
| Language supplied, fitted key | 3/4 | 3/4 |
| Language and generating prefix values supplied | 4/4 | 4/4 |
| Language and full generating key supplied | 4/4 | 4/4 |

In nine of 16 views a single exchange affecting a seen handle gave the historical language model a higher prefix score than the generating key. In the other seven views the fitted and generating scores tied and no such exchange improved or tied the generating score. The latter is a local search check. In none of the 16 did the generating score beat the best fitted score. More exhaustive optimization of that objective cannot make the generating assignment the unique optimum in those nine views.

Sallust 0 was the only original refusal. In each view multiple fitted seen assignments shared the best prefix score for Latin. Supplying the language removed that admission obstacle. The four transpositions tying the generating score in each of those views are a separate comparison against the generating assignment, which had a lower score than the fitted leaders.

Each row covers the same 134 forecast signs in five lines. The two views share one passage. The three margins are the minimum natural-log likelihood gain over the four original rival laws, with the original threshold ln(20) = 2.996. Prefix scores sum the frozen integer trigram weights within fitting lines. Swaps are all exchanges among the 26 handles that change at least one seen mapping; better and tie counts are relative to the generating score.

| Passage | View | Fitted margin | Seen-corrected margin | Full-key margin | Fitted prefix | Generating prefix | Swaps better / tied / tested |
|---|---|---:|---:|---:|---:|---:|---:|
| Guizot 0 | IT | 6.168 | 6.168 | 7.266 | -1023053145 | -1023400733 | 1 / 0 / 322 |
| Guizot 0 | ZL | 1.692 | 11.187 | 12.286 | -1031620066 | -1042044138 | 3 / 0 / 322 |
| Guizot 1 | IT | 19.080 | 22.329 | 22.329 | -1011756569 | -1029791437 | 5 / 0 / 322 |
| Guizot 1 | ZL | 18.457 | 23.628 | 23.628 | -990159330 | -1007787162 | 6 / 0 / 322 |
| Guizot 2 | IT | 30.810 | 30.810 | 30.810 | -1008254808 | -1008254808 | 0 / 0 / 322 |
| Guizot 2 | ZL | 32.117 | 32.117 | 32.117 | -995119304 | -995119304 | 0 / 0 / 322 |
| Guizot 3 | IT | 34.192 | 34.192 | 34.192 | -979069899 | -979069899 | 0 / 0 / 315 |
| Guizot 3 | ZL | 38.158 | 38.158 | 38.158 | -994683446 | -994683446 | 0 / 0 / 315 |
| Sallust 0 | IT | 30.826 | 45.802 | 45.802 | -1047280912 | -1052295192 | 2 / 4 / 319 |
| Sallust 0 | ZL | 33.599 | 48.575 | 48.575 | -1056032367 | -1061421419 | 2 / 4 / 319 |
| Sallust 1 | IT | 37.591 | 37.591 | 37.591 | -1078018812 | -1078018812 | 0 / 0 / 315 |
| Sallust 1 | ZL | 44.228 | 44.228 | 44.228 | -1063267725 | -1064292428 | 5 / 0 / 315 |
| Sallust 2 | IT | 52.191 | 52.191 | 52.191 | -1049765043 | -1049765043 | 0 / 0 / 315 |
| Sallust 2 | ZL | 56.508 | 56.508 | 56.508 | -1048685077 | -1048685077 | 0 / 0 / 315 |
| Sallust 3 | IT | -7.654 | 32.267 | 34.056 | -1031567030 | -1039661244 | 1 / 0 / 310 |
| Sallust 3 | ZL | -1.138 | 38.783 | 40.572 | -1036220506 | -1041910998 | 2 / 0 / 310 |

Both earlier endpoints and all four rival laws reproduced before the intermediate comparison. IT retained its duplicated and clipped signs. Every completion used one consistent assignment across the suffix. The underlying reader would have to learn these mappings before seeing the later passage. Exposure, the supplied language and the supplied values limit this diagnostic to explaining practice. The original paired forecast remains parked. Per-view results and unrounded gains · [Earlier endpoints](PAIRED_FORECAST_SUPPLIED_KEY.md)
