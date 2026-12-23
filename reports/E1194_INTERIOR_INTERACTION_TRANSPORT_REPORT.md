# E1194 — Interior glyph-pair advantage carries to reused validation leaves

## Plain language

We asked whether the spelling advantage found on training leaves would carry
to different leaves. The models had already been fixed. They agreed at spaces
and on when words end, and differed only in predicting a glyph after two
earlier glyphs within the same word. Those predictions can be compared even
though the derived validation files omit the first word of each line.

The full pair model improved prediction in both transcriptions. It gained
0.041 bits per known-tail glyph in ZL and 0.016 in IT. Both gains exceeded the
preset threshold. This strengthens the evidence that treating the two preceding
glyphs independently loses useful information inside words. The leaves were
previously evaluated and the transcriptions describe the same manuscript.
The result is evidence about spelling structure. A reading and a historical
explanation remain open.

## Results and verification

Protocol freeze `c18fc3a381`, model and scope freeze `b5599211ac`.
Four archived E1193 TRAIN result files supplied the exact fitting count cubes.
Dividing their sum by four within each view recovered the full TRAIN counts.
Producer and audit agreed on both fits before either VAL ledger was opened.
All original 307 ZL and 702 IT lines and 17 groups per witness were accounted
for. The known-tail unit rule excluded zero ZL and 34 IT lines. All 17 groups
remained in each view and passed support. The first word is unavailable, so
its eligibility under the TRAIN unit rule could not be checked.

| Witness | Scored lines | Tail glyphs | Interior glyphs | FULL − HYBRID, bits per tail glyph | Paired group range | Negative groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 307 | 9,784 | 5,754 | .040524363 | [.031022973, .051832749] | 0 / 17 |
| IT EVA | 668 | 22,595 | 12,942 | .016438054 | [.005797790, .026727818] | 5 / 17 |

The audit verified separate identity-first parsing, unit replay, interior
factors, line and group effects, and all paired draws. Eight source-free
checks passed. Each VAL phase decoded 1,361,267 bytes and took under one second.
The model inputs and all four scoped E1111 passes are closed. Records retain
identities and numerical scores without saving reconstructed validation words.
No f7/f57, additional VAL, FINAL, provider TEST, STA, raw transcription or
image access occurred.

Outcome `TRANSPORT`. This is a robust conditional constraint in the tested
representation, with reused validation and related witnesses. It falls short of
an intermediate breakthrough because representation robustness, focused external
prior-art checks, and fresh confirmation remain unresolved. Test a defensible
alternative treatment of compound signs on eligible TRAIN before considering
any fresh confirmation scope. See
[the protocol](../experiments/E1194_INTERIOR_INTERACTION_TRANSPORT_PROTOCOL.md),
standing authority application
and exposure closure.
