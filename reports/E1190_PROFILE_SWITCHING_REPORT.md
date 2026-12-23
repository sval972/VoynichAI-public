# E1190 — Spelling-profile persistence across linked lines

## Plain language

Earlier work found that keeping a spelling profile across a leaf predicted the
text better than choosing a new one on every line. We tested a middle ground.
It keeps a common leaf profile at the start of each verified chain of lines,
then allows a small chance of redrawing the profile at each link. The three
models use the same archived line probabilities and give the same prediction
for any single line in isolation.

Both persistent models outperform independent line choices. The model that
allows switching earns only a small gain over the leaf-wide model, and both
uncertainty ranges include zero. The audit reproduced the result. This test
leaves the timing of possible profile changes open. The profiles predict
spelling variation and do not establish language, writer, or meaning.

## Result and verification

Freeze `2f29463ddd`. Both link gates passed. ZL used 682 lines from 43 groups,
including 226 links across 35 groups. IT used 1,575 lines from 45 groups,
including 1,213 links across 43 groups. No lines or groups were omitted.

| Witness | SWITCH − LEAF, bits/glyph | Paired group range | SWITCH − IID | LEAF − IID |
| --- | ---: | --- | ---: | ---: |
| ZL EVA | .000207467 | [−.000525278, .001279654] | .014148113 | .013940646 |
| IT EVA | .000424853 | [−.000800017, .001863719] | .014603142 | .014178289 |

Both contrasts against IID had entirely positive ranges and cleared .005.
The SWITCH versus LEAF comparison missed the criterion in either direction.
Registered outcome `UNRESOLVED`. The previous leaf advantage over IID is
reproduced from the same fitted line factors, with no new independent evidence.
Only one fixed redraw rate and the existing audited geometry were used.

Four source-free tests passed. The backward audit recovered the same line
identities, chains, anchor likelihoods, group scores and paired draws. The two
phases each read 2,257 archived TRAIN score packets and one TRAIN prior bundle,
3,908,734 decoded bytes. Both passes on all 2,258 files are consumed and closed.
Producer 16.915 s and auditor 3.519 s. Count, fit rows, word spellings and target
labels never entered the calculation. See [the protocol](../experiments/E1190_PROFILE_SWITCHING_PROTOCOL.md)
and exposure closure.
