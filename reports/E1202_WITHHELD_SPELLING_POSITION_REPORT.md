# E1202 — The positional advantage on withheld spellings is mixed

## Plain language

We asked whether knowing the position inside a word helps when the model has
never seen that complete spelling. A fixed rule picked whole spelling types
before fitting. Every occurrence of a picked type was kept out of every fit.
We scored the models on words from different physical leaves, preserving the
withheld and allowed results separately.

For withheld spellings, position-aware separate effects beat the pooled pair
model in ZL. In IT the average was positive, but its uncertainty range crossed
zero. The test therefore missed its joint criterion. On allowed spellings the
position-aware separate-effects model beat the pooled pair model in both
transcriptions. The result leaves productive transfer unresolved across the
two views. Removing exact spellings also reduced the training sample, so the
test cannot isolate the effect of missing a spelling from the loss of evidence.

## Results and verification

Freeze `7ccd2bcfb4`. The ZL withheld set comprised 389 types, 1,267 words and
5,839 grouped units. IT comprised 718 types, 3,000 words and 13,646 units.
Their support gates passed with 3,245 and 7,529 target-position events and
36 and 41 groups with at least ten each. The original admission and physical
folds were unchanged. Fitting used interior events only from allowed types.

| Witness and subset | AGE_SEP − POOLED_FULL, bits per subset glyph | Paired group range | Pooled |
| --- | ---: | ---: | ---: |
| ZL withheld | .036786 | [.012034, .061162] | .017197 |
| IT withheld | .011247 | [−.006072, .029992] | −.006732 |
| ZL allowed | .028067 | [.015029, .042119] | .032599 |
| IT allowed | .035440 | [.024785, .047646] | .030912 |

`MISSED` under the registered equal-leaf endpoint. The other fixed comparison
shows that fitting pair effects separately at each position performed much
worse than the position-aware separate-effects model on withheld spellings.
AGE_FULL minus AGE_SEP was −.118014 ZL and −.108817 IT, with both ranges wholly
negative. These are diagnostics under a single fixed type mask and reduced
fit, rather than proof of a lexical mechanism. A hash-selected outcome score
is conditional on the evaluation subset and is not renormalized over its words.

Seven source-free checks passed. The audit reproduced type selection, the
absence of withheld types from all fits, event replay, fits, scores and paired
draws. Producer and auditor each ran about 7.8 s. Four derived TRAIN passes
closed. No protected input was used. The next candidate tests what the
position information measures by comparing grouped-glyph age and literal
codepoint age at identical glyph events. See
[the protocol](../experiments/E1202_WITHHELD_SPELLING_POSITION_PROTOCOL.md),
results and
exposure closure.
