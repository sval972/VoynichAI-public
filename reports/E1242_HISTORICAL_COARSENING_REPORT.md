# E1242 — The historical exchange advantage survives alphabet coarsening

## Plain language

We kept the same historical word pairs and mapped every
codepoint outside the 22 most common to a single class. This
gives different spellings a chance to look identical. We then
checked whether the advantage of the original spellings over
the exchanged versions remained.

The expanded reading's advantage fell from 57.2 to 56.5
percentage points. This specific coarsening leaves the
historical effect largely intact. It does not show that the
Voynich transcription preserves the same distinctions. The
corpora still differ, and the native comparison was uncertain.

Next return to the manuscript and test whether a word's
remaining interior helps predict its first glyph once a
shorter local context is supplied. This uses all eligible
words and measures prediction directly.

## Frozen results

Freeze `fb2212ecf4`. `HISTORICAL_GAIN_RETAINED`, independent
`AUDIT_PASS`. Equal-page original-minus-exchanged attestation
fractions on the same 295 pairs and 112 pages.

| Reading | Exact | Coarsened | Paired attenuation and range |
| --- | ---: | ---: | ---: |
| Expanded DIPL | .5720 | .5652 | .0068 [−.0022,.0168] |
| Abbreviated FAC | .5773 | .5647 | .0126 [.0019,.0246] |

The coarsened DIPL lower bound was .5109. The OTHER category
covered 153 of 3,292 original query codepoints in DIPL and 181
of 3,264 in FAC. No exchange became inert. The result concerns
this one mapping in this edition. It supplies no reading or
certified intermediate breakthrough.

Five checks passed. Producer 8.74 s, auditor 10.91 s. Two
historical archive and two sealed numeric result passes closed.
See the [protocol](../experiments/E1242_HISTORICAL_COARSENING_PROTOCOL.md)
and closure.
