# E1186 — Matched word length in the published shelf model

## Plain language

Could the counter in Izumo’s proposed generator make word lengths more uniform
even when the same symbols and word endings occur equally often on average? We
compared the published rule with a version that forgets how far along a word it
is. Both started at the same neutral address and generated one word. We matched
their expected local event counts exactly and calculated their length spreads
without sampling.

Both versions averaged 4.3000 glyph units per word. The counter reduced length
variance from 3.3542 to 2.7063 squared glyph units, about 19.3%. The counter is
sufficient to produce that narrowing in this comparison. The calculation applies
to the published model’s first neutral-start word. Its fitted inventory includes
f7 and the result gives no new evidence about how the manuscript was written.
Earlier fits on separate TRAIN material remain negative at their registered
thresholds. Next, check whether a line’s last word needs a separate stopping rule
even when the generator is given the line’s word count.

## Exact comparison and verification

Freeze `d73343ee5d`. The only input was the sealed E1184 transition kernel.
Forward propagation yielded the source word law on lengths 1–8 and expected
event counts on 83 visited addresses. Pooling those counts across word ages
preserved the glyph marginals and exact flow. Every pooled address had a path to
absorption. The common exact mean was `3996662220592087/929454704640000`.

The auditor reconstructed source occupancy from incoming edges and length
probabilities backward. It verified the pooled flow, the solution for expected
remaining length and both exact variances with the frozen alternative moment
identity. Decision `SOURCE_NARROWER`, audit `AUDIT_PASS`. Three source-free
correctness tests passed. Producer 0.115 s and auditor 0.036 s each read 106,510
decoded bytes. Both derived-kernel passes are closed. Full exact values and
checksums are in the receipts.

This test neither reproduces the complete A-2 layout result nor ranks models
on Voynich folios. It isolates a property of the published kernel under a
particular entry condition. The E1182 and E1183 native results remain separate.
See [the protocol](../experiments/E1186_MATCHED_SHELF_LENGTH_PROTOCOL.md) and
exposure closure.
