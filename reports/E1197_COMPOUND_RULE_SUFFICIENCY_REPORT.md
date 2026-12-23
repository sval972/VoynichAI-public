# E1197 — Joint prediction helps even for three single-character glyphs

## Plain language

The earlier interior result might come from compound signs. We built a rival
that keeps the full pair rules whenever either preceding sign is a compound.
It also keeps the full model's choice between single and compound output and
its probabilities for each compound. Only the choice among individual single
characters after two single characters uses separate glyph effects.

The full model still predicted better in both transcriptions. This rejects
compound-specific rules as a sufficient explanation within the tested
representation and frozen models. It leaves the interpretation of each sign
open. One distinct alternative is that combining different positions inside
words makes their glyph effects look interactive. A model that knows its
position in the word could test that explanation.

## Results and verification

Freeze `21536157c6`. Both support gates passed. ZL had 9,941 eligible
three-singleton events in 41 groups with at least ten. IT had 22,646 and 43.
The denominator remains all 75,960 tail glyphs from 2,137 lines and 86
witness-specific groups. Both rivals agree on stopping and near-space factors.

| Witness | FULL − COMPOUND_RULE, bits per tail glyph | Paired group range | COMPOUND_RULE − HYBRID | Paired group range |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | .019474245 | [.007430087, .028702660] | .013863942 | [.006134331, .021019403] |
| IT EVA | .012302875 | [.008619512, .015829224] | .003530808 | [−.002316561, .008762597] |

`SINGLETON_JOINT_ADVANTAGE`. Both primary gains cleared the .005 margin. The
compound rule helps relative to HYBRID in ZL. Its range in IT includes zero.
The two contrasts sum to the frozen E1193 gain in each view. The primary
contrast is a test on a complete normalized tail law, with zero difference
outside the specified single-character identity prediction.

Six source-free checks passed. The audit built the replacement table explicitly
and recovered the producer's conditional score, each line's event hash, group
scores and paired draws. Producer 3.248 s, auditor 3.157 s. Four TRAIN frame
and four numeric archive passes closed. No refit or VAL access. EVA singleton
and compound are transcription categories. The result concerns known word
boundaries and eligible TRAIN tails. E1194 supports the wider interior result
on reused VAL, while this more specific claim remains TRAIN-only. See
[the protocol](../experiments/E1197_COMPOUND_RULE_SUFFICIENCY_PROTOCOL.md),
results and
exposure closure.
