# E1192 — Two-glyph address interactions improve prediction

## Plain language

Can a model predict the next glyph by combining two separate rules, one for
each of the previous two glyphs? Or does it need to know which pair occurred?
We compared these options with a model that uses only the nearer glyph. All
three used the same training counts and the same word-ending rule. Each forecast
was scored on training leaves excluded from its fit.

The model with separate rules improved substantially on using only the nearer
glyph. Giving the model a separate rule for each pair improved predictions
further, by 0.073 bits per glyph in ZL and 0.038 in IT. Both gains cleared the
preset margin. This provides a constraint on simpler shared-rule models. A pair
rule can capture interactions at word boundaries or inside words. The next test
will ask whether giving pair-specific rules only to positions near a space can
account for the gain.

## Results and verification

Freeze `2b6744ee83`. All 75,960 eligible glyphs on 2,137 lines from 86
witness-specific groups were scored. All rivals received the first word and
tail word count. They shared E1182 CONSTANT stopping. Fits used the same
half-count smoothing on the same possible cells and left the double-space
address absent.

| Witness | SEPARABLE − RIGHT | Paired group range | FULL − SEPARABLE | Paired group range |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | .178877740 | [.150190571, .203289082] | .073309454 | [.052604485, .089377772] |
| IT EVA | .175461038 | [.158819262, .190492817] | .038435206 | [.019882187, .051791343] |

Registered outcome `JOINT_ADVANTAGE`. FULL beats SEPARABLE in 38 of 42 ZL
groups and 37 of 44 IT groups. The pooled gains are .086864284 and .050489430.
The additive model preserved all three two-way count margins while removing
the three-way log interaction. A different scaling order and initialization
recovered the same fitted probabilities. The audit also rebuilt events and
counts and verified all scored lines, groups and resampling draws.

Nine source-free checks passed. The producer ran 4.533 s and the auditor
4.863 s, each decoding 424,519 bytes. All four registered derived TRAIN passes
are closed. The two transcriptions are related and the underlying training
folios have been reused. The evidence discriminates these fixed probability
laws. It leaves other sharing mechanisms, physical writing, and language open.
See [the protocol](../experiments/E1192_ADDRESS_SEPARABILITY_PROTOCOL.md),
results and
exposure closure.
