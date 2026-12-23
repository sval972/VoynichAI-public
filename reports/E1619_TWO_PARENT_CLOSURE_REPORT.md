_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1619 — Two-parent recombination leaves the one-seed obstruction in eight groups

## In plain language

The earlier one-edit copier could reach every corroborated spelling
with a single starting form in most manuscript groups, while 11 needed
more. We gave it another operation. It could copy the beginning of one
available word and the ending of another, with at least two signs from
each. It could draw on every recorded form in other training groups
and use any observed intermediate form. It could choose the most
favorable order and any single observed form as its new start.

The added operation resolved three groups. Two needed no new starting
form, and one needed exactly one. Eight still required more than one,
which meets the registered eight-group breadth rule. The audit matched
the full result. This constrains the tested rule even after it gains
the ability to recombine available fragments.

The rule can use only observed words and equal-length parents. An
unrecorded bridge, a different splice rule or an omitted source of
words could change what is reachable. The earlier one-bridge experiment
already shows sensitivity to an unrecorded form under a different rule.
The next question is whether using two real donors helps predict a
whole unfamiliar word when the model has to assign it a probability.

## Frozen comparison and closure

`ONE_SEED_OBSTRUCTION_SURVIVES_SPLICING`, exact `AUDIT_PASS`, freeze
`ad12f4be7989a6999fe825ed3f060118dd11ff8f`. The original baseline
reproduces 3,900 types, 17,489 edges, 501 components and 11
obstructed groups out of 45. The paired anchors preserve all 3,063
positions and 1,114 types on 441 agreed tails among 679 common lines.
The augmented closure uses all four original witness-and-unit worlds,
with no mixing within a single recombination operation.

| Group | Edit-only minimum for anchors | Unreached after zero seeds | Best remaining after at most one seed |
| --- | ---: | ---: | ---: |
| f102 | 2 | 2 | 1 |
| f103 | 2 | 2 | 1 |
| f105 | 3 | 2 | 1 |
| f106 | 4 | 2 | 1 |
| f108 | 5 | 5 | 4 |
| f111 | 3 | 1 | 0 |
| f56 | 2 | 0 | 0 |
| f58 | 7 | 4 | 3 |
| f76 | 2 | 0 | 0 |
| f80 | 4 | 2 | 1 |
| f85_f86 | 6 | 5 | 4 |

The 34 groups already within the edit-only budget remain within it
by monotonicity. Exact seed and target digests, group inventories and
all original line provenance remain preserved. Counts in the last
two columns are unreachable corroborated **types**, not minima for
the number of additional independent introductions. E1589–90 and
E1617 have different operation or stock assumptions and stand.
No language, sound, intended segmentation, meaning or certified
intermediate breakthrough.

Complete results are byte-identical, SHA256
`8f4b9d6a33393b9ace594674db63fd12fa597179d759954951fbe6161325b152`.
Producer 4.94 s and auditor 12.59 s, both below 117 MB. Two exact TRAIN
passes consumed and closed. No E1588 payload, raw transcription,
