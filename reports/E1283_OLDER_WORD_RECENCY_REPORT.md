# E1283 — Recency among older words gives no reliable advantage

## Plain language

We asked whether earlier words are more likely to recur if
their last appearance was more recent. We left out any word
that had appeared in either of the two nearest positions.
Among the remaining earlier words, one model favored the most
recent and one favored the oldest. Both used the same weights
in opposite order. A third gave every candidate equal weight.
All three used the same overall probability of reusing an
eligible word.

Favoring recent words scored slightly better than favoring
old words in IT, below the preset margin. Favoring recent words
did not reliably beat equal weighting in either transcription.
This leaves the recency question unresolved for these older
words and does not revisit immediate copying.

## Frozen evidence

Freeze `9257488c74`. `UNRESOLVED`, independent `AUDIT_PASS`.
Both support gates passed. ZL had 2,905 eligible targets in
40 physical groups, including 91 older-type reuses across
23 groups. IT had 7,340 targets in 44 groups, including 252
older-type reuses across 33 groups. All eligible targets
were scored, including the unchanged-probability cases.

| Contrast, bits per eligible target | ZL mean [95% group range] | IT mean [95% group range] |
| --- | ---: | ---: |
| RECENT minus OLD | +.00284 [−.00885, +.01165] | +.00677 [+.00049, +.01256] |
| RECENT minus TYPE | −.00133 [−.00823, +.00364] | +.00150 [−.00184, +.00451] |
| OLD minus TYPE | −.00418 [−.00852, +.00097] | −.00528 [−.00820, −.00233] |

No law meets the .01-bit and sign rule against both others
in both witnesses. The RECENT minus TYPE upper range is
below .01 in each. The fixed rank weights, 1/12 copy mass,
exclusion of the nearest two positions, and related TRAIN
witnesses limit this result. There is no conclusion about
historical inscription order, language, or meaning. No
intermediate breakthrough is certified.

Five owned checks and both actual metadata preflights passed.
Four derived TRAIN frame and eight numeric passes closed.
Producer 5.84 seconds, auditor 6.74. Close the exact rank
comparison. Next consider whether neighboring equal-length
words that differ by one glyph tend to differ at a word edge
more often than a spelling model predicts within that same
set of alternatives. This tests a substitution-position
prediction distinct from E022's neighbor similarity and
E1159's full-word edit channel. See
[protocol](../experiments/E1283_OLDER_WORD_RECENCY_PROTOCOL.md)
and closure.
