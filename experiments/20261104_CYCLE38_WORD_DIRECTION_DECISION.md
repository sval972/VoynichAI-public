# Cycle 38 block 4 — When is word-order direction identifiable?

E1233 accounted for a directional score on unspaced lines and E1234
supplied line endpoints without fixing bigram counts. E1259 left
alternate interiors after fixing word endpoints and counts. E1260
and E1262 found no resolved clock or preceding-ending winner.
The joint word constraints can make certain directional models
identical. A test should isolate that before interpreting any score.

| Candidate | Predictions and decision |
| --- | --- |
| Verify reversal symmetry and compare directional backoff on the same class | A symmetric trigram fit must agree under reversal once its denominators are class constants. Directional bigram smoothing can still change the relative candidate weights. Select the exact algebra and bounded score comparison. |
| Repeat the full line direction comparison | Different support and a closed endpoint grid. Park. |
| Add a fourth preceding glyph | Could add predictive capacity without resolving what direction already means under the current conditioning. Park. |

Use E1255's exact sealed word classes and all off-fold word occurrences.
The empirical part can identify a useful smoothing direction on these
cases. The algebra supplies a stricter statement about what this kind
of evidence can distinguish. Neither supplies historical reading direction.
