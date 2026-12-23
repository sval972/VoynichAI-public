# E1409 — Small adjacency residual for c-bearing words

4 November 2026. Cycle 67 block 4. Freeze `213fb04e49`.
SMALL_RESIDUAL. Independent AUDIT_PASS.

## Plain-language account

We counted neighboring words that both contain literal `c` in the
interiors of manuscript lines. For comparison, we redistributed the
`c` flags only among slots of the same word length in the same half
of the same line. This kept the actual lengths, broad positions,
and the inventory of flags intact.

Both transcriptions had slightly fewer neighboring pairs than the
shuffle expected. The differences and their uncertainty ranges
were within the prespecified band of 20 pairs per 1,000 edges in
either direction. The finding limits large local effects under
these controls. A small deficit, particularly in ZL, remains
compatible with the evidence.

The test fixes the number of `c`-bearing words in each line. A
distinct next question is whether those words are concentrated
on particular lines within a folio after conditioning on their
length and position. The current test cannot answer that question.

## Evidence

The estimates and paired resampling ranges are equal-group
observed-minus-expected pairs per 1,000 eligible edges.

| Witness | Edges | Observed pairs | Exact-reference expectation | Residual and range |
|---|---:|---:|---:|---:|
| ZL | 2,722 | 247 | 256.972 | −7.281 [−15.838, −.694] |
| IT | 7,296 | 659 | 683.856 | −4.390 [−9.615, .204] |

The pair count could vary on 93 lines in 20 ZL groups and 255
lines in 34 IT groups, passing both support gates. Those lines
contributed 592 and 1,770 edges. The primary denominator includes
deterministic edges. The small-residual result is for that full
edge population. It need not hold in the more restricted mobile
population. The binary flag also discards which grouping or
spelling is present. Neither a writing mechanism nor a reading
is established, and the result falls short of an intermediate
breakthrough.

## Verification

The producer calculated joint probabilities with falling factorials
and used unordered pairs of edges for the second moment. The auditor
used combination ratios and ordered edge pairs. Both reproduced
enumerated fixtures, agreed on exact moments and retained all
2,257 line identities. Four sealed TRAIN archive passes are closed.
