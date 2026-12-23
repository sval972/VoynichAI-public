# E1380 — Stripped-core training helps length more than spelling

4 November 2026, cycle 61 block 5. UNRESOLVED under the joint attribution rule. Independent audit passed.

## Plain-language account

The previous study gave the stripped-core model lower scores on unfamiliar words, with uncertainty in both transcriptions. We split those scores into two questions. How much probability did the model give the correct core length, and how much did it give the actual glyph sequence among cores of that length? The two original models already agree on the probability of the edges given the core.

The stripped-core model predicted unfamiliar core lengths slightly better in both transcriptions. Its glyph-sequence estimates were lower at the same lengths, though both ranges crossed zero. The unfavorable total point estimates therefore come from spelling at a given length. The joint attribution remains unresolved under the preset rule.

This closes the current edge-model sequence. The next candidate asks whether the one-edit concentration seen in Voynich also occurs in a known-writing control when word-length and group-vocabulary opportunities are matched.

## Frozen results

Equal-group CORE minus RAW gains and paired 95% group bootstrap ranges, in bits per unfamiliar-core word.

| Quantity | ZL | IT |
|---|---:|---:|
| Total literal word | −.083595 [−.210196, .024871] | −.058825 [−.169521, .030020] |
| Core length | +.007357 [.005755, .009189] | +.006271 [.005407, .007154] |
| Glyph sequence given length | −.090953 [−.218303, .017240] | −.065096 [−.175430, .023234] |
| Length minus sequence | +.098310 [−.011015, .226511] | +.071367 [−.016191, .181191] |

All 3,317 unfamiliar-core tokens and 17,676 input words retain their original roles. The all-word length gains are +.008609 and +.005235 bits per word. The original E1379 point estimates are preserved. The group intervals differ slightly because this attribution uses its own frozen paired draws.

## Verification and limits

The producer propagated the probability of reaching each length. The auditor propagated the corresponding terminal probabilities backward. Both reproduced the original model masses and accounted for all 120 length tables with a residual mass at most (10^{-12}). Each literal score splits into the length and sequence components, and the shared edge score cancels. Production took 46.76 seconds and audit 35.41 seconds. Six registered passes are closed under freeze `c59b67317b`.

This is a score attribution within two fixed laws on related TRAIN transcriptions. It gives no independent evidence about linguistic stems, a historical production mechanism or a reading, and falls below the intermediate-breakthrough standard.
