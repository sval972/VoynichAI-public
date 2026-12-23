# E1275 — The word model shifts disputed-cut odds toward insertion

## Plain language

We compared two transcriptions of 50 lines that have identical
glyphs and differ by one space. Both models used the same
probabilities for the possible word counts. Within a count, one
model treated each placement equally. The other gave higher
weight to sequences of words that fit a spelling and word-ending
model learned from lines where the transcriptions agree.

The word model favored the added space in 38 of the 50 lines.
The equal-placement model favored it in 26. Holding the count
probabilities fixed, the word model shifted the odds toward
insertion by 1.81 bits on average across physical groups. Most
of that gain came from cases where IT records the extra space.
The result shows that the spelling and stopping model changes
the model's preference beyond count and placement opportunity.
It cannot tell us whether the extra space is physically present.

The word model also predicts typical word lengths. The next
comparison can use the same count probabilities and a model
that learns first, interior and last word lengths while ignoring
the identity of the glyphs. That would test how much of the
insertion preference needs glyph-specific spelling evidence.

## Frozen evidence

Freeze `8499efc558`, `WORD_FAVORS_INSERTION`, independent
`AUDIT_PASS`. The sample has 50 single-cut cases in 21 physical
groups. The other two disputed lines are companions for count
integration where in a queried group, but are never scored.
418 agreed lines were eligible for fitting. Each fit used 291–361
lines outside the target fold. The count integration used only
the 374 glyph strings in scored groups and supplied no recorded
counts or masks from those groups.

| Contrast, bits per dispute | Equal-group mean [95% group range] |
| --- | ---: |
| WORD odds minus equal-placement odds | +1.81369 [+.60975, +2.88222] |
| WORD insert minus omit | +2.28442 [+1.02583, +3.52802] |
| Equal-placement insert minus omit | +.47073 [−.16691, +1.09604] |
| Shared count posterior ratio | +2.45187 [+1.81889, +3.08640] |
| WORD placement given count | −.16745 [−1.37768, +.91700] |
| Equal placement given count | −1.98114 [−2.06815, −1.87839] |

The primary increment meets the .25-bit and sign criterion.
Both models use a shared count posterior informed by the glyph
strings under the spelling model. It cancels in the primary
contrast. Within the two different counts, WORD weakens the
placement penalty for the larger mask relative to the uniform
allocation. Its own placement component has an uncertain sign.
The positive joint odds partly reflect the shared preference for
the larger word count.

| Witness with extra cut | Cases | WORD favors insert | Equal placement favors insert | Opposite model decisions |
| --- | ---: | ---: | ---: | ---: |
| ZL | 9 | 5 | 4 | 3 |
| IT | 41 | 33 | 22 | 15 |

The descriptive equal-group increments are +.20229 bits for
the nine ZL cases and +2.35876 for the 41 IT cases. These are
selected, imbalanced cases on shared TRAIN folios, with no
independent replication or witness-specific success criterion.
The two unresolved image cases also go different ways under
WORD, insertion on f24v.9 and omission on f43r.2. Neither image
supplied a target or tie-breaker. No physical correction,
language inference or certified intermediate breakthrough follows.

Six owned checks and both metadata preflights passed. Four
derived TRAIN frame passes closed. Producer 4.29 seconds and
auditor 5.62 seconds. See [protocol](../experiments/E1275_SINGLE_CUT_ODDS_PROTOCOL.md)
and closure.
