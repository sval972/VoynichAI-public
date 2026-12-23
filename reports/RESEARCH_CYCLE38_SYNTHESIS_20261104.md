# Cycle 38 — Context across word interiors and line order

## Plain language

Neither counting from the end of a word nor using the preceding word's
ending reliably improved prediction of fixed-edge interior order. The
first comparison had an execution failure after saving its output.
A separate numeric check recovered the scores and ranges. The second
comparison passed its source audit.

A symmetric three-glyph model gives exactly the same normalized
probabilities in both directions when adjacent counts and edge glyphs
are supplied. Directional smoothing changes those probabilities, with
no reliable winner across the transcriptions. At the line level, the
two tested whole-word adjacency rules also leave the conditional order
unresolved. The exact symmetry result narrows how direction scores
can be interpreted.

## Six blocks

| Block | Evidence and decision |
| --- | --- |
| 1, E1260 | Original producer failed at the completion receipt after saving scores. Two audit passes retired. |
| 2, E1261 | Numeric check verifies the saved unresolved outcome. Original source audit stays retired. |
| 3, E1262 | Previous ending beats the line-opening control in IT, but neither view supports an improvement over pooled context. |
| 4, E1263 | Exact symmetric reversal equality in all 119 cases. Directional smoothing changes 118 cases, with no joint winner. |
| 5, E1264 | With line inventory and per-slot glyph constraints fixed, directed and unordered word-pair rules both fail to separate from uniform. |
| 6, review | Close the interior clock, carry and direction grids. Retain the exact reversal condition and the new line-order population. |

## Next cycle

Check whether the same fixed-inventory line-order diagnostic detects
ordering in the aligned historical control. Preserve original
conservative run boundaries and pair the two readings where feasible.
Check for overlap with E1115, E1176, E1209 and the E1256 historical
within-word test. Freeze a matched support gate before reading either
archive. If the recorded runs supply too little variation, park the
historical control without changing its scope and select a different
production prediction. No result from one historical edition can
identify a Voynich language or generalize to all writing.

No intermediate breakthrough is certified.
