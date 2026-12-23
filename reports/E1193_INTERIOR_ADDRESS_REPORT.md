# E1193 — Pair-specific glyph rules still help inside words

## Plain language

The previous test found that two preceding glyphs predict the next glyph better
as a pair than as separate effects. Perhaps this happens only near spaces,
where a special word-boundary rule might be enough. We gave a new model the
full pair rule for the first two glyphs after every space and refit separate
effects everywhere else. We compared it with the full pair model.

The boundary rules helped, but the full model still won in both transcriptions.
Its remaining gain came entirely from positions whose two predecessors were
inside the same word. A successful simpler mechanism needs to account for those
interior dependencies as well as the effects at spaces. The next useful check
is whether this fixed interior contrast survives on the already-authorized,
previously evaluated validation groups.

## Results and verification

Freeze `8d4c3cf712`. The test supplied the first word and word count. All
models used the same word-ending law and predicted all 75,960 tail glyphs on
2,137 lines across 86 witness-specific TRAIN groups. Below are gains in bits
per all predicted glyphs, with paired physical-group bootstrap ranges.

| Witness | FULL − HYBRID | Paired group range | HYBRID − SEPARABLE | Paired group range |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | .033338187 | [.017291618, .047226799] | .039971267 | [.031324679, .049642268] |
| IT EVA | .015833684 | [.008659633, .022481477] | .022601523 | [.009727622, .031760351] |

Registered outcome `INTERIOR_JOINT_ADVANTAGE`. FULL beat HYBRID in 37 of 42
ZL groups and 37 of 44 IT groups. All 9,778 ZL and 23,375 IT near-space
predictions matched exactly between FULL and HYBRID. The interior sample
included 13,014 ZL and 29,793 IT glyphs. The original E1192 total gain was
reproduced in both views. The frozen positional diagnostic attributed .041347
and .022322 bits per all glyphs of that original gain to the interior, and
.031962 and .016113 to near-space events. The hybrid comparison separately
allows the shared interior model to be refit, so these diagnostics need not
equal its gains.

Twelve source-free checks passed. Producer 5.660 s, auditor 6.194 s. The audit
reconstructed the events and fits, verified the exact boundary match and all
resampled scores. Four exact TRAIN passes closed. Related witnesses and reused
training folios limit independence. The result constrains these local models
under the frozen representation. It does not establish glyph identities,
physical tablets, language, or a decipherment. See
[the protocol](../experiments/E1193_INTERIOR_ADDRESS_PROTOCOL.md),
results and
exposure closure.
