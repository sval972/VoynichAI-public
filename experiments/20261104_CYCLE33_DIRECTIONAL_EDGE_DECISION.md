# Cycle 33 — Locate the word-free model's reverse score gain

E1232's continuous model predicts glyph order at a supplied length
using the two previously scanned glyphs. Its reverse gain was
.017219 ZL and .009393 IT bits per grouped unit. The primary
difference from the word model was unresolved. E1231 showed that
line-length prediction accounts for very little of the word-model
gain. These comparisons leave the role of the line edges open.

| Candidate | Competing predictions | Decision |
| --- | --- | --- |
| Attribute the continuous score to endpoints and internal pair normalization | Direct endpoint accounting predicts a practically negligible internal contribution. A distributed consequence of edge-count imbalance predicts a positive internal contribution in both views. An internal effect of the opposite sign would show that the endpoints overcome a countervailing term. | Select. The unchanged law has an exact decomposition and the frozen scores can verify it. |
| Supply line length and the two endpoint pairs to the latent word model | A remaining directional gain would extend beyond the supplied pairs. | Defer. This needs a new normalized word-model calculation, and the simpler baseline should be interpreted first. |
| Test reading direction from an external historical control | A textual mechanism could have a directional signature distinct from an edge convention. | Park. No bounded control presently ties this score to historical reading direction. |

Reverse and forward smoothed triple numerators match term by term.
For a fitting fold define A as counts of a glyph pair as the first
two elements of a triple, and C as counts as the last two. A minus
C is exactly the first-pair count minus the last-pair count. For
each evaluated line, the reverse-minus-forward score equals its
first-two-transition difference plus the log smoothed A at the
first pair minus the log smoothed C at the last pair, plus the
sum of log smoothed A minus log smoothed C across internal pairs.
Keep the end terms together as the direct endpoint component.
The internal contribution reflects training edge imbalance and
query pair frequencies, even though it can affect many positions.

Use the unchanged E1232 model, cohort and physical folds. Compare
the exact internal contribution with zero at prespecified practical
margins, verifying the sum against the archived directional score.
Use exact derived TRAIN frames and sealed E1232 numeric outputs
after history reconciliation. No word-model refit, raw source,
protected input, image, external access or new fit parameters.
No claim of textual direction follows.
