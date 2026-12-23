# E1221 — Raw edge frequencies do not improve the two-sided predictor

## Plain language

Earlier tests gave the predictor glyphs from only one side of its target.
Here it sees the two preceding and two following glyphs together. We
compared its usual glyph frequencies with frequencies specific to the
distance from the word start or end. Every version used the same
neighbors, word lengths, fitting events and target positions.

Neither edge model improved the prediction over the two-sided reference.
The start-based model performed worse in both transcriptions, and the
end-based model performed worse in IT. The result does not establish
that edge distance has no value. This test swapped in raw frequencies
by position. The next test will fit position weights after accounting
for the four neighbors, to see whether useful information remains.

## Frozen outcome

Freeze `8b9286ddec`, `UNRESOLVED`, independent `AUDIT_PASS`. All
2,137 lines, 86 witness-specific groups, and 3,108/6,808 ZL/IT
differing targets remained. Equal physical-group means in bits per
differing glyph with paired ranges.

| Witness | START over POOLED | END over POOLED | END over START |
| --- | ---: | ---: | ---: |
| ZL | −.062439 [−.093057, −.034005] | −.032951 [−.065560, .005179] | .029488 [−.007933, .070624] |
| IT | −.063335 [−.096654, −.030325] | −.046508 [−.089692, −.010536] | .016828 [−.023419, .056823] |

Neither clock met the joint positive criterion or the equivalence
criterion. The reference uses a normalized product of neighbor-pair
likelihoods given the target glyph. The score does not test every
way of using four neighbors, model full words, or establish a
reading direction, historical process, or language.

Four invented-data checks passed. The independent count and
log-score calculations matched all results. Producer 5.34 s,
auditor 7.33 s. Four exact TRAIN frame and four numeric readiness
passes closed. See the
[protocol](../experiments/E1221_BOTH_CONTEXT_POSITION_PROTOCOL.md),
results and closure.
