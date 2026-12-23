# E1203 — Both position counts help, with no joint winner

## Plain language

We tested two ways to measure where a glyph occurs inside a word. One counts
the previous grouped glyphs. The other counts the typed letters that represent
those same glyphs. Both predict the same next glyph from the same two-glyph
history. We compared positions where a compound earlier in the word makes the
counts disagree.

Both counts predicted better than ignoring position. Counting typed letters
had a small average advantage over counting grouped glyphs in both views.
The advantage met the criterion in IT. ZL's uncertainty range crossed zero,
so the joint decision remained unresolved. This does not establish what a
historical writer counted. The next useful test is whether position still
helps when the model must infer where the spaces go.

## Results and verification

Freeze `adba3faa9b`. ZL had 4,185 shifted targets and 38 groups with ten or
more. IT had 9,381 and 43. The models fit the same events where both positions
were between 3 and 7. Both use five strata, the same separable prior and the
same grouped glyphs. All unshifted and out-of-range factors are shared.

| Witness | GROUPED − LITERAL | Paired range | GROUPED − POOLED | LITERAL − POOLED |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | −.008189 | [−.023509, .006757] | .139612 | .147801 |
| IT EVA | −.010761 | [−.021570, −.000185] | .101712 | .112473 |

Bits per shifted target, equal group weights. Both ranges against the pooled
separable predictor were positive in both witnesses. The whole-tail
contributions and all leaf scores are retained separately. `UNRESOLVED` under
the registered joint criterion. Exact grouped glyphs and typed character
offsets are transcription features. Related witnesses and adaptive TRAIN
reuse limit independence. No physical unit or language is identified.

Eight source-free checks passed. The audit reconstructed the offsets from
each prefix, reproduced identical fitting totals, checked the fits and all
score draws. Producer 9.554 s, auditor 10.595 s. Four derived TRAIN passes
closed. See [the protocol](../experiments/E1203_POSITION_CLOCK_PROTOCOL.md),
results and
exposure closure.
