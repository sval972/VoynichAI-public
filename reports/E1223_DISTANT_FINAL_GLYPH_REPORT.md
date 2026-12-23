# E1223 — The first glyph does not clear the final-glyph prediction threshold

## Plain language

We tested whether a word's first glyph helps predict its final glyph
after accounting for the two glyphs nearest the end and the word's
length. A competing model used the third glyph back from the end
instead. Both models predicted the same final glyphs on physical
groups excluded from their fits.

Neither extra glyph met the preset improvement threshold in both
transcriptions. The first glyph gave very small gains in each.
The nearby third-back glyph gave a larger estimate in ZL, with
an uncertainty range that included zero. This leaves the two
explanations unresolved. The next study shifts from individual
word positions to an assumption relevant to reading labels. It
tests whether the same spelling model can serve label-format
records and running text on the same pages.

## Frozen outcome

Freeze `cf495f43d1`, `NEITHER_OVER_BASE`, independent `AUDIT_PASS`.
Both support gates passed, with 1,431 ZL and 3,122 IT final-glyph
targets. Twenty-two and 33 physical groups had ten or more targets.
The original 2,137 lines and 86 witness-specific groups remained
in the records. All values are equal-group bits per eligible
final glyph, with paired ranges.

| Witness | FIRST over BASE | THIRD_BACK over BASE | FIRST over THIRD_BACK |
| --- | ---: | ---: | ---: |
| ZL | .002032 [−.009443, .013636] | .012871 [−.002373, .026694] | −.010839 [−.031310, .009567] |
| IT | .003612 [−.005238, .012197] | .001756 [−.010440, .013431] | .001856 [−.012701, .015306] |

Two IT first-glyph field levels used the exact no-increment fallback.
The model scores glyph identity given that the word stops at this
position. It neither predicts length nor tests other forms of
nonlocal dependence. The result establishes no affix, sound, meaning,
or historical process. Eight invented-data checks passed. Producer
8.16 s, auditor 9.96 s. Four exact TRAIN frame and eight numeric model
passes closed. See the
[protocol](../experiments/E1223_DISTANT_FINAL_GLYPH_PROTOCOL.md),
results and closure.
