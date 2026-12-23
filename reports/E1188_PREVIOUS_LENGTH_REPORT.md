# E1188 — Previous word length and stopping in interior words

## Plain language

In Izumo’s shelf model, starting a word resets the counter and carries the
previous word’s final glyph across the space. We tested whether remembering the
previous word’s length also helps predict where an interior word ends. Three
predictors used the same glyph and word-ending baseline. One remembered whether
the previous word exceeded four glyph units, one used the word two positions
back, and one used a shared adjustment across all lengths.

Remembering the immediately previous length slightly worsened the average
prediction compared with the shared adjustment in both transcriptions. It also
failed to beat the two-positions-back control consistently. The estimated gains
were close to zero, and the independent audit agreed. This narrows the case for
the specific carry rule we tested. More detailed length effects and other types
of memory remain open. The next cycle decision should favor an independently
specified production constraint over further adjustments to shelf stopping.

## Verification and limits

Freeze `f5a5e55120`. The gate passed in both witnesses. ZL had 9,467 matched
events and 38 groups with ten or more. IT had 27,094 and 43. The scored sample
comprised 600 ZL lines (13,769 units, 41 physical groups) and 1,354 IT lines
(33,919 units, 44 physical groups). Short lines with no eligible interior words
remain in the records, including the one ZL group with zero scored units.

| Witness | NEAR − GLOBAL, bits/unit | Paired group range | NEAR − FAR, bits/unit | Paired group range |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | −.000182229 | [−.001529618, .001138234] | −.000648670 | [−.002526018, .000905687] |
| IT EVA | −.000061047 | [−.000610388, .000473939] | .000182288 | [−.000240571, .000642541] |

All four comparisons miss the .005 margin and have ranges crossing zero. The
FAR diagnostic was .000466440 for ZL and −.000243336 for IT. All signed group
effects, fitted offsets and the audit’s line and draw checks are preserved.
Twelve source-free checks passed. The producer used 5.751 s and the audit 22.809 s.
All four derived TRAIN passes are closed. The test supplied word count and paid
prefix history and used a fixed binary length split. Related transcriptions and
previously used training folios limit evidential independence. This result neither
identifies a production mechanism nor establishes length independence. See
[the protocol](../experiments/E1188_PREVIOUS_LENGTH_PROTOCOL.md),
results and
exposure closure.
