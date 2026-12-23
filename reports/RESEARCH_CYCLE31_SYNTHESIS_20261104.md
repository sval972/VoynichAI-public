# Cycle 31 — Spelling and segmentation after controlling local information

## Plain language

Giving a predictor glyphs on both sides weakened the case that word-edge
distance adds independent spelling information. Neither raw position
frequencies nor fitted position weights cleared the joint threshold.
The first glyph also failed to improve final-glyph prediction reliably
once nearby glyphs and word length were supplied.

The strongest result came from a different question. With word counts
hidden, the position-aware model assigned more probability to the
recorded spacing in both transcriptions. Much of the uncertainty remains.
The next study will calculate the exact most probable segmentation
and measure how often it agrees with the annotation.

## Evidence and decision

- [E1221](E1221_BOTH_CONTEXT_POSITION_REPORT.md) and
  [E1222](E1222_CONDITIONAL_EDGE_WEIGHTS_REPORT.md) left the conditional
  two-sided position contribution unresolved under their fixed models.
- [E1223](E1223_DISTANT_FINAL_GLYPH_REPORT.md) found neither distal first
  glyph nor third-back glyph passed the final-glyph improvement rule.
- [E1224](E1224_MATCHED_LABEL_PROSE_SPELLING_REPORT.md) found too little
  same-page, exact-length support for the cross-format comparison.
- [E1225](E1225_KNOWN_COUNT_SPACE_LOCATION_REPORT.md) stopped at the
  archived model-axis check. No individual-gap result exists.
- [E1226](E1226_HIDDEN_COUNT_LINE_MASK_REPORT.md) gives a positive
  comparison for the probability of a whole recorded line mask, including
  gains from both count and within-count placement.

Close the exact position, label/prose and failed individual-gap scopes.
Prioritize absolute recoverability of the whole mask over another
conditional spelling variant. This targets reproducible inference under
the existing models. The supplied first word and glyph grouping remain
important constraints. No reading or intermediate breakthrough is
established.
