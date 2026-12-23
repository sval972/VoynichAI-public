# E1951 - Remembering complete words shifts familiarity and still misses recurrence

## In plain language

The grammar predicted missing word halves better than the alphabet
alone, but gave too much probability to unfamiliar spellings. We
added memory of earlier examples from other groups. One version
remembers word pieces that occurred next to the same join sign.
The other remembers exact words that contained the supplied half.
Both give memory the same weight at each word position.

Complete-word memory lowered the expected rate of unfamiliar
spellings more than the sign-based memory. It improved the exact
repeat rate slightly, but it still predicted too few repeats.
Both memory versions lost prediction score at the point in all
four comparisons with the original grammar. Better familiarity
calibration alone therefore cannot justify either change.

## Frozen results

| Witness and fixed side | Word memory vs grammar, bits/slot | Word vs sign memory, bits/slot | Exact deficit, word memory | Unfamiliar excess, grammar → word memory |
|---|---:|---:|---:|---:|
| ZL heads | −.05427 [−.09524,−.01504] | +.00957 [−.01254,.03190] | 2.031 | 53.506 → −8.577 |
| ZL tails | −.03268 [−.07114,.00370] | −.00324 [−.02307,.01516] | 2.747 | 64.699 → +4.239 |
| IT heads | −.03804 [−.06987,−.00494] | +.04012 [.02063,.05945] | 1.642 | 43.618 → −23.957 |
| IT tails | −.01751 [−.04284,.00773] | +.00594 [−.00962,.02176] | 2.549 | 47.521 → −16.212 |

The WORD_MEMORY over SIGN_MEMORY practical criterion clears
in IT heads only. Both head-fixed losses against GRAMMAR
have wholly adverse ranges. The tail-fixed ranges cross
zero, with negative point and deletion means. Support
for distinct memory distributions is 4,175–11,891 slots
in 43 or 45 groups. Words unfamiliar to other folds,
including 1,520 ZL and 2,947 IT moving targets, all remain
in their own witness denominators.

The exact deficits are per thousand all-width different-line
same-page pairs. The unfamiliar excess is per thousand original
slots. All three laws miss the complete rate comparison in all
four panels. Negative unfamiliar excess means too few unfamiliar
forms were predicted. Outcome MATCHED_WORD_MEMORY_OPEN.

## Verification, implications and next action

Freeze 876e21b9432ecb1d30622402ed15f6da94f78be2.
Exact arithmetic preserves normalization within each slot and
evaluates all independent pair probabilities. Original geometry,
counts and E1950 grammar forecasts reconcile on all 366 panel-pages.
The archives are byte-identical. Phases took 30.66 and 31.69 seconds
under 161 MiB. Two exact TRAIN and two compiled DFA passes closed.
No raw text, images, original external rule bodies or protected data
were accessed.

This comparison still receives one real half and word geometry.
It concerns remembered spelling forms on reused TRAIN and
related transcriptions. No lexical meaning, language, historical
word formation or certified intermediate breakthrough follows.
Next calculate the greatest possible repeat rate along the
continuous blend from grammar to complete-word memory, including
only weights compatible with the unfamiliarity tolerance.
This will assess the named family without selecting a fitted
weight from the held answers.
[Protocol](../experiments/E1951_MATCHED_WORD_MEMORY_PROTOCOL.md) |
Closure.
