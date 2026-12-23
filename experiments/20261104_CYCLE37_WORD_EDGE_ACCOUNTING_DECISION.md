# Cycle 37 block 5 — Where can the two models distinguish word order?

E1258's context model has higher point scores than the edge model,
with both ranges crossing zero. The score may come from choosing
the glyphs just inside the edges or from ordering the remaining
interior after those glyphs are supplied. The original comparison
combines both. E1233 decomposed line-model scores for a different
edge mechanism. E1213 and E1221 predicted individual glyphs.

| Candidate | Predictions and decision |
| --- | --- |
| Factor each saved score by the observed second and penultimate glyphs | An edge-focused advantage is concentrated in the pair probability. Extra interior ordering contributes when multiple candidates remain at that pair. Select exact accounting and count both kinds of opportunity. |
| Refit with a larger context | Could change ranking, but leaves the existing score difference unexplained. Park. |
| Retest only the favorable native groups | Would alter the original test after the result. Park. |

The original class members and fitted rational probabilities are
already sealed. This block can establish where the conditional scores
vary without reopening the original model or population. It does not
test physical order or reclassify E1258's unresolved decision.
