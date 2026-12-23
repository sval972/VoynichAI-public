_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1251 — Documented abbreviations also give unresolved cross-line retention

4 November 2026. Cycle 36 block 2. Freeze `e7ff3e80ce`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

The Voynich test found no clear evidence that a spelling carries its
initial q from one line to another. We applied the same agreement
calculation to a historical text where editors identify the abbreviated
forms and their expansions. We matched occurrences of the same expanded
word on the same page, with the same position in a conservative reading
run and the same neighboring endings. Then we checked whether consecutive
matches on different lines tended to agree on using an abbreviation.

There were 21 agreements where the independent-placement rule expected
about 26.5. A rule that discourages agreement scored better, but the
difference fell short of the test's threshold. The result shows that an
inconclusive retention test can coexist with documented optional marks.
It gives no basis for identifying Voynich q as an abbreviation.

The next manuscript question is whether the same spelling changes its
q status in the predicted direction when the preceding ending changes.
That would test response to context and retention together rather than
increase the weight or change the distance in the completed test.

## Frozen evidence

| --- | ---: |
| Accepted / excluded aligned records | 59,158 / 4,068 |
| Marked changed / unchanged among accepted | 21,275 / 37,883 |
| Conservative runs / original page events | 11,347 / 123 |
| Noninitial targets | 47,811 |
| Eligible cross-line links | 1,772 |
| Links in score-variable cells | 67 |
| Score-variable cells / original page events | 30 / 25 |
| Observed / expected agreements | 21 / 26.452 |
| Observed minus expected | −5.452 |
| Holm-adjusted upper / lower tails | .98317 / .07695 |
| Copy / avoidance log₂ likelihood ratios vs local | −8.001 / +2.717 |

The exact support gate passed. No cell exceeded 50,000 assignments.
The unadjusted lower tail was .03848. The frozen rule adjusts both
directions, leaving the result unresolved. Earlier E014 tested
neighboring-edge information using shuffled whole forms. This study
tested binary mark agreement along ordered occurrences after fixing
exact expanded spellings and expanded neighbor endpoints.

The producer used a path recurrence and the auditor enumerated assignments.
They reconstructed the same aligned forms and neighbor contexts, with
byte-identical outputs. Both receipts and output hashes were verified.
Four derived historical archive passes are closed. This is a comparison
within one scholarly edition, with supplied expanded spellings, recorded
run boundaries and cell mark counts. No native text was evaluated and no
cross-corpus significance test was run. No intermediate breakthrough is
certified.
