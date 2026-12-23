# E1230 — Tracking word position helps in either scan direction

## Plain language

We tested whether the benefit of tracking position within words
depends on which end of an unspaced line the model starts from.
We fitted the same kinds of models in both directions. Each model
saw every glyph and had to account for all possible word breaks
and counts. In both directions, tracking word position improved
prediction in both transcriptions. The difference between those
improvements was small and uncertain, with opposite point
estimates in ZL and IT.

Both versions gave the lines higher probability when fitted and
scored in reverse. This comparison counts how well the models
predict the number of glyphs as well as their identities. It also
changes which edge word is treated as the opening. The next test
will remove the contribution of line length to see whether the
reverse models also predict glyph sequences better at the same
length. The score gives no evidence of how to read a passage.

## Frozen comparison

Freeze `890d4496b3`. `UNRESOLVED`, independent `AUDIT_PASS`.
Equal-group mean bits per grouped glyph with 2,000 paired draws.
Positive values favor the first direction or model listed.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Forward AGE_SEP over POOLED_FULL | .016444 [.009299, .023103] | .017118 [.012811, .021294] |
| Reverse AGE_SEP over POOLED_FULL | .019582 [.012809, .026678] | .014751 [.010529, .019261] |
| Forward minus reverse age gain, primary | −.003137 [−.011710, .005463] | .002366 [−.003037, .007614] |
| Forward minus reverse POOLED_FULL | −.032221 [−.047157, −.018483] | −.030905 [−.039248, −.021787] |
| Forward minus reverse AGE_SEP | −.035359 [−.049143, −.022416] | −.028539 [−.038437, −.018598] |

The directional interaction meets neither directional criterion
nor equivalence. The last two comparisons are prespecified
diagnostics. All 2,137 lines and 86 witness-specific groups remain,
with 26,208 ZL and 60,541 IT grouped glyphs. Reversal preserves
the grouped unit identities and count fit, while moving the
original last word into the opening role. The result is about
these matched fitted procedures on adaptive TRAIN. The two
transcriptions are related. This is neither an intermediate
breakthrough nor evidence for a historical reading direction.

Eleven scientific checks passed. Producer 49.46 s, auditor 64.83 s.
The two constructions agreed on the reverse event identities,
leaf likelihoods and bootstrap results. Four exact derived TRAIN
frame and eight numeric archive passes are closed. See the
[protocol](../experiments/E1230_DIRECTIONAL_AGE_PROTOCOL.md),
closure and
[next decision](../experiments/20261104_CYCLE32_DIRECTIONAL_LENGTH_DECISION.md).
