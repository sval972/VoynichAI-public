# E1250 — Cross-line retention of leading q remains unresolved

4 November 2026. Cycle 36 block 1. Freeze `33335a565d`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

We asked whether repeated spellings carry their initial q with them from
one line to another. The comparison used otherwise identical spellings
on the same page, in the same position class, and with the same neighboring
ending conditions. We held fixed how many q forms each group contained
and counted how often consecutive occurrences on different lines agreed
on whether to use q.

Both transcriptions showed slightly more agreements than expected if q
were assigned independently within those groups. The excess fell short of
the frozen threshold in both. The independent-placement rule also scored
better than the tested copying rule, which doubles the weight for each
agreement, and better than the corresponding avoidance rule. The tested
copying rule receives no support. Weaker retention remains unresolved.

A useful next comparison would ask how the same diagnostic behaves for
documented abbreviation variants in a historical text. That could show
what an inconclusive result can and cannot tell us about optional marks.
The historical alignment and line identities must qualify first.

## Frozen results

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Eligible slots | 4,917 | 11,766 |
| Eligible links | 477 | 1,950 |
| Links in cells where the score can change | 79 | 464 |
| Score-variable cells | 28 | 132 |
| Physical groups with score-variable cells | 12 | 18 |
| Observed agreements in variable cells | 41 | 251 |
| Expected agreements in variable cells | 37.817 | 240.542 |
| Observed minus expected | +3.183 | +10.458 |
| Holm-adjusted upper tail | .61103 | .37872 |
| Holm-adjusted lower tail | 1 | 1 |
| Copy log₂ likelihood ratio vs local | −.4364 | −9.4106 |
| Avoidance log₂ likelihood ratio vs local | −6.7206 | −29.6148 |

Both transcriptions passed the 12-cell and six-group support gate. No
cell exceeded the assignment cap. A link crosses lines but need not join
physically adjacent lines. Agreement includes both marked and unmarked
pairs, with chance agreement calculated at the exact cell count. The
comparison supplies spellings, positions, neighboring endings and q totals.
It leaves line-specific and longer-range propensities unspecified.

The producer used a binary path recurrence. The auditor enumerated all
admitted assignments and obtained byte-identical outputs by view. Both
receipts and all four output digests were verified. Four E1248 TRAIN
output-ledger passes are closed. The findings concern a fixed rule on
related, adaptively reused transcriptions. No reading, language evidence,
or intermediate breakthrough is established.
