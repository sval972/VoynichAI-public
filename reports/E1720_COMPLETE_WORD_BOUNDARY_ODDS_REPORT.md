# E1720 — The y-to-q cue helps complete-word forecasts and falls short in generation

## In plain language

The preceding word's ending helps predict how the next word is
spelled. With the same spelling, familiarity and page-copying
rules, a model that raises the odds of a q start after y beats
both a model that ignores the ending and one that lowers the odds.
This holds across the two transcriptions of eligible training pages.

When asked to generate its own words, the forward model starts
too many words with q overall. It also underestimates how much
more often q appears after y when the rest of the spelling, page
and line position are held fixed. A useful cue in prediction is
therefore only one part of the mechanism the generator needs.
These results concern transcription patterns. They establish no
word meaning, historical prefix, sign unit or language.

The next comparison will ask whether the cue works better by
choosing between two spellings of the same remaining word, or
by shifting probability across different remaining words.

## Frozen results

Outcome `FORWARD_BOUNDARY_SCORE_ADVANTAGE`. On all eligible
positions, positive numbers are equal-group bits per complete word.
Paired group resamples are conditional on fixed fits and adaptive TRAIN.

| Transcription | Words / groups | FORWARD − BASE | FORWARD − REVERSE |
| --- | ---: | ---: | ---: |
| ZL | 4,318 / 43 | +.018502 [.008673, .028273] | +.053790 [.033212, .073974] |
| IT | 11,101 / 45 | +.017937 [.011073, .025303] | +.049756 [.035587, .064922] |

All four primary comparisons clear the .01 point margin and
positive lower endpoint. The FORWARD − BASE novel panel is
unresolved in ZL, +.008521 [−.002293, .020650], and positive in
IT, +.015506 [.004864, .026900]. This is no joint unfamiliar-word win.

| Transcription | Measure | Observed | FORWARD median [39-draw range] |
| --- | --- | ---: | ---: |
| ZL | q-start rate | .142546 | .167476 [.143423, .189271] |
| ZL | preceding-y rate difference | .130472 | .096511 [.045137, .142560] |
| ZL | exact remainder residual per retained pair | .004148 | .001145 [−.000156, .002996] |
| IT | q-start rate | .119898 | .143383 [.126332, .160992] |
| IT | preceding-y rate difference | .121561 | .077913 [.051279, .112005] |
| IT | exact remainder residual per retained pair | .005390 | .001928 [.000496, .003648] |

Exact matched variable support is 409 occurrences in 89 cells
and 16 groups in ZL, 1,557 in 259 cells and 26 groups in IT.
All generated support checks pass. The forward version misses
all three boundary criteria in both views. The ZL rate difference
is inside the draw range and misses the .03 distance from median.
Generated width misses in both views in these draws. The IT
stretch check also misses for FORWARD. No joint generation pass.
The two witnesses and repeated adaptive training studies are
correlated evidence. No certified intermediate breakthrough.

## Verification and closure

The auditor reconstructs the absorption calculation by contraction,
uses the alternate typed-word implementation and replays the
whole evaluation. `AUDIT_PASS` maximum difference 2.132e−14.
The phases took 40.7 and 36.3 seconds and used under 116 MB each.
Two exact E008 derived TRAIN passes closed. No native retry.
[Protocol](../experiments/E1720_COMPLETE_WORD_BOUNDARY_ODDS_PROTOCOL.md)
and closure.
