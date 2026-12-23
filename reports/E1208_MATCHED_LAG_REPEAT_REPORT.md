# E1208 — The repeat shortfall occurs at both distances

## Plain language

The earlier model predicted too few adjacent repeats, but an immediate-copy
option did not beat copying from two words back. We checked whether the
baseline also misses repeats at that second distance. Both distances were
scored at exactly the same target words, using the recorded number of words.
For the two-back prediction the calculation includes the intervening word.

The model predicted too few repeats at both distances in both transcriptions.
We could not establish a reliable difference in the size of the shortfall.
This makes a broader recurrence explanation worth testing. One possibility
is that a line contains a restricted set of spellings, regardless of their
local order. The next comparison will hold the line's word inventory fixed
and test how much of the observed repetition follows from that alone.

## Results and verification

Freeze `b181142735`. Same eligible lines, words, and physical groups as
E1207. Targets are the third through last tail word, giving 3,577 ZL and
8,832 IT opportunities for each lag. All 2,137 lines remain in the mean,
including those without a target. Expected counts use unchanged AGE_SEP,
the last glyph of the supplied first word, and recorded word counts.

| Witness | Adjacent observed / expected | Two-back observed / expected | Adjacent residual per line | Two-back residual per line |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 42 / 16.703 | 44 / 12.884 | .029199 [.005478, .055663] | .047526 [.010525, .108308] |
| IT EVA | 93 / 36.040 | 108 / 32.583 | .029593 [.014668, .045954] | .031450 [.015585, .048870] |

`BOTH_LAGS_UNDERPREDICT`, `UNRESOLVED_DISTANCE`. Equal-leaf near-minus-far
residuals are −.018328 ZL [−.088230, .031701] and −.001857 IT
[−.022523, .018137]. These ranges leave differences in either direction
possible. The result rejects the fitted local spelling law as an adequate
explanation for the mean of these repeat counts. It does not identify a
historical memory range or imply that the two distances are equivalent.

Six source-free checks passed. The audit matched all original E1207 identities
and outcomes, used independent suffix propagation, contraction and matrix-power
arithmetic, and reproduced all paired draws. Producer 6.012 s, auditor 7.152 s.
Four TRAIN frame and twelve numeric passes closed. No historical or protected
input was opened. This is a fixed conditional mean check on reused TRAIN,
with related witnesses. It establishes no language or certified intermediate
breakthrough. See [the protocol](../experiments/E1208_MATCHED_LAG_REPEAT_PROTOCOL.md),
results and
exposure closure.
