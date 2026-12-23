# E1291 — Earlier-page variants improve on exact repeats alone

## Plain language

Words from older lines on a Voynich page helped predict the
spellings of later words. We asked whether this advantage
comes from seeing the exact same word again. We compared
one rule that favored exact repeats with another that gave
the same reward to exact repeats and also favored words
that differ by one or two glyphs. Both rules had the same
earlier-page words, length and boundary information.

Adding variants improved predictions in both transcriptions,
and an independent calculation reproduced the gain. Exact
repeats explain some of the predictability. For these rules,
similar spellings carry additional information. The two
transcriptions represent the same manuscript, and the test
uses previously studied training material. A comparison
with known historical writing is the next step toward
learning whether this effect distinguishes mechanisms.

## Frozen comparison

Freeze `5b2f0a6e4c`. Both support gates passed. Of 984 ZL
targets, 262 had exact earlier-page matches and 694 had
variant matches. Of 5,819 IT targets, 2,214 had exact matches
and 4,831 had variants. These categories can overlap when
different donors match the same target. Geometry and target
support were identical to E1290. The variant-only means
and pooled estimates reproduced E1290 within the frozen
tolerance.

| Contrast, bits per target | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| BOTH minus EXACT, primary | +.07678 [+.03508, +.12424] | +.04341 [+.01907, +.06565] |
| BOTH minus VARIANT | +.01306 [+.00304, +.02452] | +.02207 [+.01501, +.03006] |
| BOTH minus BASE | +.09336 [+.04855, +.14279] | +.06913 [+.04073, +.09578] |
| EXACT minus VARIANT | −.06372 [−.11225, −.01974] | −.02134 [−.04212, +.00254] |
| EXACT minus BASE | +.01658 [+.00374, +.03104] | +.02571 [+.01775, +.03434] |
| VARIANT minus BASE | +.08030 [+.03778, +.12920] | +.04706 [+.02186, +.06972] |

Means weight physical groups equally. Pooled BOTH minus EXACT
was +.04832 in ZL and +.04325 in IT. The registered outcome is
`VARIANTS_ADD`. This constrains the tested exact-recurrence
predictor on the stated opportunities. It does not isolate
historical copying, morphology, topical vocabulary, transcription
or any other source of the association. No reading or certified
intermediate breakthrough follows.

Five owned checks and both metadata preflights passed. The
producer (19.76 s) and independent probability audit (22.34 s)
agreed. Four derived TRAIN frame and twelve numeric passes
closed. See [the protocol](../experiments/E1291_VARIANTS_BEYOND_REPEAT_PROTOCOL.md)
and the closure.
