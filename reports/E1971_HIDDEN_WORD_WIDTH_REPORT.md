# E1971 - Complete spelling forecasts with unknown word width

## In plain language

Earlier models were told how many typed signs a word contained.
We removed that clue and gave every model a choice among all
familiar lengths. Other lines on the same page helped predict
both the length and the spelling within that length. The two
gains added together in each transcription. The models still
predicted too few exact repeats between lines. The next test
will keep these complete-word probabilities fixed and ask
whether the missing repeat and near-repeat rates favor
same-length edits or edits that change length.

## Frozen evidence

**HIDDEN_WORD_WIDTH_BOTH_SCORE_COMPONENTS**, exact audit. No
target width or true half entered any model. The true physical
line, indexed role, off-fold familiar status and real donor
words still entered. Word width is the number of typed codepoints.

| Witness | Local width gain | Local spelling gain | Complete local gain |
| --- | ---: | ---: | ---: |
| ZL EVA | .05460 [.02221,.08946] | .12215 [.05918,.19147] | .17675 [.10795,.24344] |
| IT EVA | .05934 [.03090,.08753] | .06318 [.01419,.11694] | .12252 [.06129,.18425] |

Values are equal-group bits per familiar target and fixed 95%
group ranges. All component gains meet the .02 point and deletion
rule with positive lower endpoints. Width supports are 3,710/11,083
positions in 30/42 groups and spelling supports are 3,228/10,464.
The spelling component reproduces E1962's recorded OTHER versus
LOCAL calculation. The contribution from predicting width is new.

| Witness | Both broad | Local width only | Local spelling only | Both local |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 12.235 | 11.802 | 11.208 | 10.408 |
| IT EVA | 8.631 | 8.094 | 7.242 | 6.319 |

These are observed minus expected exact repeats per thousand
different-line familiar pairs. The best both-local law has
ranges [3.997,19.742] and [4.061,9.056]. It misses the ±1
criterion in both witnesses and every deletion. The models can
predict equality for a pair whose actual typed widths differ.
No true lengths enter the pair moments, and support is not
restricted to same observed width.

## Verification and limits

Both archives are byte-identical at freeze 7d7c7e1f24. All 183
page and 252 parity frames, familiar counts, pair opportunities,
observed matches and reference spelling effects reconcile with
published E1962 outcomes. Producer 67.0 s and auditor 66.9 s,
each at about 99 MiB peak. Two E008 strict TRAIN passes close.
No prior aggregate, raw, protected, image, historical, grammar
or external source was opened.

This result is held prediction in adaptive TRAIN with a smaller
information budget. The witness views are related. It does not
identify which written signs constitute physical length or
establish a production process, language or translation.

[Protocol](../experiments/E1971_HIDDEN_WORD_WIDTH_PROTOCOL.md) |
Closure
