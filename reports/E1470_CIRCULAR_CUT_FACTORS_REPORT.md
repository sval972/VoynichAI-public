# E1470 — Familiar word edges predict the circular break better

4 November 2026, cycle 79 block 4. `EDGE_BETTER`, independent
`AUDIT_PASS`. Frozen in `bc59d3ea98`.

## Plain-language account

The recorded spellings scored better than moving one sign
between word edges. We separated two possible sources of
that advantage. One forecast rewards familiar starts and
endings. The other rewards breaking the circle where an
unlikely three-sign sequence would otherwise occur inside
the word. Both use the same spelling model and compare
every distinct starting point.

Familiar starts and endings were much better predictors of
the recorded break in both transcriptions. At line ends the
second factor performed worse than giving every starting
point equal odds. Adding that factor to the edge forecast
helped clearly on the penultimate control. At line ends the
combined forecast's gain over edges alone was uncertain.
The uncertainty was also too large to establish that edges
alone are sufficient. These comparisons locate information
in the fitted spelling law and fall short of an intermediate
breakthrough.

## Frozen results

Equal-group bits per unfamiliar circular order. Parentheses
give paired 95% resampling ranges.

| Final-word contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Edge minus uniform | +1.407 (+.940, +1.746) | +1.182 (+.901, +1.437) |
| Removed transitions minus uniform | −2.176 (−3.330, −1.175) | −1.750 (−2.856, −.913) |
| Full minus uniform | +1.710 (+1.344, +2.007) | +1.371 (+.910, +1.765) |
| Edge minus removed transitions | +3.583 (+2.385, +4.832) | +2.932 (+2.048, +4.047) |
| Full minus edge | +.303 (−.055, +.707) | +.190 (−.271, +.596) |
| Full minus removed transitions | +3.886 (+2.894, +5.019) | +3.122 (+2.543, +3.821) |

For the penultimate words, full minus edge is +.789 ZL
[+.382, +1.371] and +.709 IT [+.463, +.976]. This comparison
is descriptive and does not measure a paired difference
between the two roles.

In the earlier first-to-end contrast, the final direct
advantage splits into edge +18.997/+17.557 and removed
transition −2.582/−2.067 bits. For the opposite move it
splits into +10.897/+10.040 and +4.662/+5.800. These exact
additive terms explain why the two moves receive different
contributions even though both scored poorly. The primary
comparison above normalizes across all possible breaks.

All 289/575 final and 177/315 penultimate targets from
E1469 remain. The audit recovered every supported original
phase score, verified the exact rational circular identity,
and reproduced all group summaries. Six derived TRAIN
passes closed. Producer 3.16 seconds, auditor 2.33 seconds.
No interpretation of a physical boundary or reading follows.

## Next decision

Screen whether the edge preference comes from how a word
begins or how it ends. Split the fixed edge factor into the
first two sign probabilities and the stopping probability.
Compare each separately with the normalized edge product
on exactly the same phases. A start-driven rule and a
stop-driven rule predict different gains on final words,
which are already known to have positional spelling effects.
Keep the interior fit fixed, recover all E1470 edge scores,
and close the phase-factor branch after that comparison.

[Protocol](../experiments/E1470_CIRCULAR_CUT_FACTORS_PROTOCOL.md) · Closure
