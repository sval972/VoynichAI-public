# E2108 — Longer history helps choose which sign follows at fixed word ends

## In plain language

Longer sign history could help predict the inside of
a Voynich word in two ways. It could help choose which
sign comes next, or it could help decide whether another
sign goes there at all. We gave all four models the same
word length, first and last two signs, line role and
knowledge of whether the spelling was familiar. We then
changed only the history available to each of those jobs.

Using longer history to choose the next sign helped
in both transcriptions. The extra benefit from better
continuation predictions is uncertain overall. It
appears among unfamiliar spellings in IT, while the
familiar words are within the registered tolerance
in both views. This narrows the earlier spelling
effect. It remains possible that the model exploits
relative positions or the signs available for a word's
middle. The next test supplies that exact inventory
and uses the same position preferences for both models.
The result gives no reading or language assignment.

## Frozen decision and support

**OPEN_OR_MIXED.** The first co-primary, BOTH minus SURVIVAL,
favors longer choice at fixed longer continuation in both
views. The second, BOTH minus CHOICE, is OPEN in both.
Neither view reaches practical equivalence on that primary.
For IT the second estimate is positive but its minimum
all-group-deletion value is .01906, below the frozen .02
threshold. ZL is .00778 and its interval crosses zero.
This preserves both findings without a joint verdict.

The complete interior support is 2,807 slots in 43
physical groups and 6,732 in 45. Four fitting folds
and one held fold rotate in each view. BASE and BOTH
recover the E2105 cohort and its +.406696/+.515599-bit
whole-middle gain. All four assign normalized probabilities
to the same exact width, outer pairs, role and finite
stock-membership class. Two hybrids change one factor
each. The initial pair and the final stop cancel in all
comparisons. Context-specific continuation still changes
weights along paths into the supplied suffix.

| Complete middle contrast | ZL [paired range] | IT [paired range] |
| --- | ---: | ---: |
| Add longer choice at fixed longer continuation | 0.41279 [0.29263, 0.53346] POSITIVE | 0.51543 [0.38150, 0.64041] POSITIVE |
| Add longer continuation at fixed longer choice | 0.00778 [-0.01589, 0.03083] OPEN | 0.02244 [0.00606, 0.03874] OPEN |
| Choice alone over base | 0.39892 [0.26603, 0.52872] POSITIVE | 0.49316 [0.36573, 0.61956] POSITIVE |
| Continuation alone over base | -0.00610 [-0.03026, 0.01615] OPEN | 0.00017 [-0.01594, 0.01581] EQUIVALENT |
| Both over base | 0.40670 [0.27558, 0.53520] POSITIVE | 0.51560 [0.38989, 0.64097] POSITIVE |

Equal group means, 2,000 paired group draws and all
single-group deletions are retained. The unfamiliar,
familiar and variable remainder counts are 1,118/2,235,
1,689/4,497 and 1,463/3,445, respectively. The table
reports complete scores for familiar and unfamiliar
groups and the score conditional on the first free sign
for the variable remainder cohort.

| Panel | Increment | ZL [paired range] | IT [paired range] |
| --- | --- | ---: | ---: |
| UNFAMILIAR | ADD_CHOICE | 0.50178 [0.32388, 0.67045] POSITIVE | 0.80196 [0.65303, 0.95579] POSITIVE |
| UNFAMILIAR | ADD_CONTINUATION | 0.00808 [-0.03210, 0.04356] OPEN | 0.05570 [0.02572, 0.08518] POSITIVE |
| FAMILIAR | ADD_CHOICE | 0.27921 [0.05607, 0.48282] POSITIVE | 0.28356 [0.12655, 0.42281] POSITIVE |
| FAMILIAR | ADD_CONTINUATION | -0.00440 [-0.01599, 0.00766] EQUIVALENT | -0.00540 [-0.01517, 0.00418] EQUIVALENT |
| REMAINDER | ADD_CHOICE | 0.40882 [0.25507, 0.57170] POSITIVE | 0.48183 [0.33047, 0.61930] POSITIVE |
| REMAINDER | ADD_CONTINUATION | 0.01032 [-0.04552, 0.05019] OPEN | 0.02898 [0.01001, 0.04935] POSITIVE |

E2088's earlier whole-word comparison holds width
probabilities fixed with neither realized word ends
supplied. Its longer-continuation gains can coexist
with this narrower result. The controlled word scores
remain predictive comparisons in extensively reused
TRAIN. Resampling groups is descriptive for fixed
fits and omits full fitting and selection uncertainty.
The spellings represent correlated readings of one
manuscript. No certified intermediate breakthrough.

## Verification and closure

Both exact E008 strict passes consumed and closed.
No reused evaluation source or results entered design
or execution. No raw, images, external, FINAL or provider
TEST. Verified numeric output agreement 3.979e−13, source
and output checksums, five disjoint held assessments,
word-class identities, both path decompositions and
all physical-group summary identities. Producer 8.977 s,
auditor 11.494 s, 182,117 encoded bytes. No native
repair. Next condition on exact interior inventory
under a shared positional baseline.

[Protocol](../experiments/E2108_FIXED_ENDS_CONTINUATION_CHOICE_PROTOCOL.md) |
Closure |
[Earlier shared-width result](E2088_TRIGRAM_CHOICE_STOP_REPORT.md)
