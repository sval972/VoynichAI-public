# E1752 — Local dependence improves complete words and reproduces adjacent edits

## In plain language

We kept the learned neighbor weights fixed and tried to predict
a whole word. The model had to give probabilities to every
possible length, class and familiarity state. We also made it
generate both words itself, using only the line layout.

The mixed rule predicted whole words better than the independent
model in both transcriptions. It also generated a realistic
number of adjacent one-edit pairs. Repetition across different
lines stayed far too low. This separates a local spelling
relationship from a wider page effect. The next steps test
the fixed forecast on the already reused pages and, separately,
ask whether the wider effect crosses line roles on training data.

## Complete-word forecasts

COMPLETE_WORD_ADVANTAGE. Equal-group full-word gains are
.03585 [.01591, .05603] ZL over 5,000 words in 43 groups and
.03036 [.01777, .04299] IT over 12,676 words in 45 groups.
Linked gains are .08006 and .06043 bits, consistent with E1751.
Unfamiliar current words use the fresh law and have zero change.
The score conditions on an earlier word only within the same line.

## Generation evidence

No model meets the joint six-measure rule. LOCAL reproduces
adjacent one-edit rates in both views. Cross-line equality and
page repeat remain too low. Both models pass unfamiliarity and
miss width. LOCAL passes exact adjacent repeats in ZL and
misses in IT. These are observed values and cohort medians:

| View / metric | Observed | FRESH | LOCAL |
| --- | ---: | ---: | ---: |
| ZL adjacent one edit | .04470 | .01920 | .04093 |
| IT adjacent one edit | .04531 | .01950 | .04357 |
| ZL cross-line equality | .00853 | .00372 | .00374 |
| IT cross-line equality | .00916 | .00442 | .00404 |
| ZL page repeats | .14262 | .07767 | .08165 |
| IT page repeats | .22262 | .14819 | .15386 |

The within-line coupling preserves the word marginals. With
independent lines, expected cross-line pair equality is exactly
unchanged. The different medians are finite-cohort variation.
This scope supplies editorial layout and shows no specific
historical process, physical sign reading, language or
certified intermediate breakthrough.

AUDIT_PASS, maximum delta 2.132e−14 and all 76 cohort hashes
agree. Producer 20.61 s and auditor 33.76 s, both under 125 MB.
Two exact E008 and two frozen parameter passes closed. The
first invented function-call error remains preserved and was
corrected before the full owned qualification. No protected,
raw, image or outside access.
[Protocol](../experiments/E1752_FROZEN_NEIGHBOR_GENERATION_PROTOCOL.md)
and closure.
