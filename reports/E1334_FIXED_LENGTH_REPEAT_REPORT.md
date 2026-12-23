_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1334 — Local spelling laws predict too few adjacent repeats even at fixed lengths

4 November 2026. Cycle 52 block 4. Freeze `8e4739aee4`.
Outcome `CHOICE_UNDERPREDICTS_REPEATS_GIVEN_LENGTHS`. Independent `AUDIT_PASS`.

## Plain-language account

We asked whether the detailed sign-choice model could predict adjacent
word repeats once it knew the exact lengths of every word and the
spellings up through the previous word. It forecast each repeat before
seeing the target spelling. The detailed-stopping and broad-position
models answered the same questions.

ZL contained 49 repeats and IT contained 48. Detailed sign choice
expected about 24 in each, with a positive shortfall under the preset
rule in both transcriptions. The other two models also expected about
23. Giving the models exact lengths fixes which word pairs can repeat.
The shortfall therefore remains even when each model has the recorded
opportunities to repeat a spelling.

Next check how much of this gap disappears if the model is supplied with
the actual word inventory on each line while keeping the exact lengths at
their original positions. That can distinguish a constraint on which words
share a line from a remaining preference for placing identical words next
to each other. The present result uses related transcriptions and the
specific local laws. It establishes no copying mechanism, reading, or
intermediate breakthrough.

## Frozen results

All 679 matched lines and 43 physical groups were kept per witness.

| Witness | Adjacent pairs | Same-length pairs | Observed repeats | Expected choice | Expected stopping | Expected broad roles |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL | 4,289 | 877 | 49 | 23.5831 | 22.9329 | 22.5096 |
| IT | 4,344 | 903 | 48 | 23.6315 | 23.0282 | 22.5966 |

The equal-group CHOICE shortfalls per line were .033831
[.009022, .059928] and .033007 [.009132, .059103]. These are the
paired central 95% ranges within each witness. The STOPPING shortfalls
were .035037 [.009944, .061419] and .034092 [.009843, .060568].
The ROLE shortfalls were .035300 [.010268, .061519] and .034335
[.009953, .060673]. The expected choice-minus-stopping difference was
.001207 and .001085 repeats per line. Twenty-four ZL and twenty-two IT
groups had negative CHOICE shortfalls. All deterministic zero pairs
remain. Same-length opportunities appeared in 42 groups in both views.

## Verification and closure

The suffix calculation integrates all future spellings consistent
with the lengths. It combines each class's observed prefix weight
with its original count and suffix probabilities before computing a
repeat forecast. The first word remains latent and other lines are
withheld from the line-marginal class update. Both implementations
checked the full tail shape probability against the established
normalizer. Exhaustive owned enumeration and 54 source-free checks
passed. Producer time was 54.83 seconds and audit time 48.95 seconds.
Compressed aggregate packets total 642,016 bytes.

All ten exact derived TRAIN passes are closed. No new fit, raw or
protected material, original annotation, image or external source was
The secondary window was unavailable.
