# E1276 — The insertion preference survives a learned word-length control

## Plain language

The earlier model favored adding a disputed space more strongly
than a model that treated all placements as equally likely.
This time we gave the comparison model a way to learn typical
lengths for the first, middle, and last words on a line.
All three models still used the same word-count probabilities.

The spelling and stopping model favored adding the disputed
space in 38 of 50 cases. The learned length model favored
adding it in 25. On average across physical groups, the word
model shifted the odds toward insertion by about 2 bits more
than the length model. That is about a fourfold shift in odds
on the geometric scale. The tested word-length distributions
cannot account for the earlier gain on this cohort.

This is a comparison between models of recorded spacing.
It leaves the actual ink and the meaning of any word open.
A next test can ask how much of the gain is captured by
adding just the glyphs beside each candidate cut to the same
length model.

## Frozen evidence

Freeze `d901697ba7`. `WORD_BEYOND_LENGTH`, independent
`AUDIT_PASS`. The full 470-line same-glyph join and each E1275
mask and source index matched. The 50 single-cut queries span
21 physical groups. Length fits used the same off-fold
common-mask lines. Both calculations normalized over every
compatible ordered length composition up to 65 glyphs per
word. E1275's WORD and COUNT odds were reproduced from their
archived probabilities with no new spelling or count fit.

| Contrast, bits per dispute | Equal-group mean [95% group range] |
| --- | ---: |
| WORD minus LENGTH insertion odds | +1.99862 [+.72231, +2.97358] |
| LENGTH minus uniform-placement insertion odds | −.18493 [−1.38449, +.99014] |
| WORD minus uniform-placement insertion odds | +1.81369 [+.64619, +2.87401] |
| WORD insert minus omit | +2.28442 [+1.10358, +3.45253] |
| LENGTH insert minus omit | +.28580 [−1.01509, +1.58099] |
| Uniform-placement insert minus omit | +.47073 [−.21056, +1.11537] |

WORD minus LENGTH is positive in 20 of 21 physical groups.
The LENGTH versus uniform diagnostic is `UNRESOLVED`.
WORD and LENGTH favor opposite options in 21 cases. The
descriptive WORD-minus-LENGTH mean is +2.91385 bits for
the nine ZL-extra cases and +1.73370 for the 41 IT-extra
cases. The comparison has no separate witness criterion,
and the same manuscript underlies both directions.

WORD models glyph identities, their local order, and stopping.
LENGTH includes position-specific lengths but has no direct
interaction among neighboring lengths. The result constrains
this fixed length explanation and does not establish how far
the useful spelling context reaches. The shared count posterior
cancels in the primary contrast. No physical gap correction,
reading, or intermediate breakthrough is certified.

Five owned checks and both metadata preflights passed.
Four derived TRAIN frame and two numeric result passes closed.
Producer 1.86 seconds, auditor 2.13 seconds. See the
[protocol](../experiments/E1276_LENGTH_MATCHED_CUT_ODDS_PROTOCOL.md)
and closure.
