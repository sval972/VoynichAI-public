_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1344 — Glyph associations transfer unevenly across recorded spaces

4 November 2026. Cycle 54 block 4. Freeze `6094d05ffa`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

We asked whether a glyph gives the same clue about the next glyph
inside a word as it does across a recorded space. We compared the
last glyph before a space and the first after it with the first
two glyphs of the same target word. The models accounted for
the two roles' different glyph frequencies. They used equal
numbers of fitting examples when estimating how the previous
glyph changes the prediction.

Associations learned inside words made predictions across spaces
substantially worse than simple glyph frequencies in both readings.
Associations learned across spaces improved prediction inside
words, although inside-word associations worked better there.
This limits the idea that the same fitted association can be
carried unchanged in both directions. The joint result remains
unresolved because the model trained across spaces failed to
improve on the frequency baseline in ZL. The result is a directional
pattern within this comparison, with the full verdict preserved.

Before this comparison we screened existing physical panels.
The E1113, E1130 and E1274 view budgets are exhausted, and their
observations do not define a matched panel of joins inside words
and across spaces. No image was reopened. This glyph-stream result
uses related transcriptions and supplies no physical ink ownership,
linguistic word boundaries or intermediate breakthrough.

Next screen whether this directional pattern also occurs in known
writing, with a common representation and comparable training
support across the two corpora. E013 supplies separate readings of
one historical edition. A known-writing occurrence would constrain
the pattern's specificity. An incompatible measurement or inadequate
overlap should close the comparison before effects.

## Frozen evidence

Bits per supported target, equal physical-group means with central
95% resampling ranges. Both roles use the same candidate word
population, but support is determined for each previous glyph and
the final scored subsets can differ.

| Reading and target role | Supported / eligible (groups) | Own minus transferred | Own minus marginal | Transferred minus marginal |
| --- | ---: | ---: | ---: | ---: |
| ZL across space | 3,606 / 4,861 (42) | .602058 [.477521, .718390] | −.018820 [−.081266, .040329] | −.620878 [−.756332, −.482404] |
| ZL inside word | 1,622 / 4,861 (42) | .916257 [.677282, 1.139413] | 1.274131 [1.069237, 1.465685] | .357874 [.247009, .467379] |
| IT across space | 8,736 / 11,609 (44) | .894408 [.738871, 1.032878] | .043782 [.000257, .083272] | −.850626 [−.989541, −.698345] |
| IT inside word | 5,004 / 11,609 (43) | 1.041531 [.935221, 1.143378] | 1.181686 [1.096976, 1.260012] | .140155 [.022773, .244411] |

All support gates passed. The registered role-specific criterion
required both own-model contrasts in all four role-reading cases.
The transferability criterion required a gain over the marginal
and equivalence to the own-role association in all four. Neither
joint criterion passed. The ledgers also retain 12/108 excluded
line identities and 56/157 singleton target positions in ZL/IT.

## Verification and closure

All 46 focused checks passed. The audit replayed normalized
probabilities using exact fractions, equal fitting counts, supported
target identities and group resamples. Both receipt checksums matched.
Producer and audit took 6.45 and 9.16 seconds. The compressed
packets total 3,849,487 bytes. Four derived TRAIN passes closed.
window was unavailable.
