# E1384 — Too few comparable ZL pairs at verified line breaks

Cycle 62 block 4. `UNASSESSABLE_SUPPORT`. Independent audit passed.

## Plain-language account

We asked whether Voynich words that differ by one written character tend to
cluster across a verified line break as they do on the same line. We counted
pairs a few words apart in each setting and checked whether there were enough
comparable pairs of the same length and relative position to estimate an effect.

One transcription supplied enough pairs, but ZL supplied only 97 comparable
cross-line pairs across 12 groups. The study required 120 across 15 groups in
each transcription. Neither a drop nor carry across line breaks was assessed.
The exact scope is closed. A separate within-line study can check immediate
clustering while preserving each line's words and its glyph junctions. That
can distinguish immediate attraction from simply putting related words on
the same line, even without enough pairs across line breaks.

## Frozen support

The study joined the full strict TRAIN frames with their sealed verified run
ledgers. All 226 ZL and 1,213 IT links and the identities of unlinked lines
remain in the output. Pair distance counts the omitted first word across the
break. The two regimes preserve their own length and endpoint-position cells.
Singleton cells and distances without opportunities in both regimes did not
enter the matched totals.

| Support measure | ZL | IT | Minimum in each |
| --- | ---: | ---: | ---: |
| Matched physical groups | 12 | 25 | 15 |
| Within-line pairs | 148 | 2,268 | 120 |
| Cross-line pairs | 97 | 1,455 | 120 |
| Expected within-line events | 10.667 | 139.243 | 3 |
| Expected cross-line events | 3.667 | 85.375 | 3 |

No effect summaries or resampling ranges were produced. The support result
provides no evidence for a reset, continuity, or intermediate breakthrough.

## Verification and closure

The producer enumerated offsets and counted opportunities with indexed word
neighbors. The auditor enumerated positions directly and checked expected counts
by crossing the two labeled endpoint lists. They agreed on the exact ledgers,
including exclusions and identities. All six passes closed under `ce7c978ff2`.
