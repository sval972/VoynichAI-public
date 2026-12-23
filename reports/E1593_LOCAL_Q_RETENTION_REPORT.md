# E1593 · Do repetitions on the same line retain their initial q?

## In plain language

We compared repeated spellings on the same page after taking away their
initial q, if present. We matched the surrounding endings and the words'
positions on their lines. One forecast treats the q placements as equally
likely within that matched set. A second uses the q rate of other spellings
on the same line. The third adds a preference for a repeated spelling to
keep the same q status on that line.

Both recordings had enough cases to compare the rules. The retention rule
did a little better than the line-rate rule on average, but both ranges
included zero. It did better than equal placement in one recording and
worse in the other. The test leaves these explanations unresolved. An
estimate from other spellings may also miss a line property that affects
particular words. Keep the earlier cross-line and broader clustering results
separate. The next study should test an independent observable.

## Frozen evidence

`UNRESOLVED_LOCAL_Q_RETENTION`, `AUDIT_PASS`, freeze
`0f998baa767d5e07796ca3c74b230c25fa64418f`. All 4,917 ZL and 11,766 IT
eligible slots remain. Twenty-nine ZL cells and 80 IT cells contain both a
same-line and a cross-line pair. The exact support threshold was 12 variable
cells in six groups. ZL has 13 in eight groups and IT has 33 in 16. There are
36 and 97 same-line pair opportunities, of which 16 and 44 are in variable
cells. Every eligible cell, including those with a constant agreement
statistic, enters the comparison.

| Gain in bits per original eligible cell | ZL mean [range] | IT mean [range] |
| --- | ---: | ---: |
| Retention minus other-word style | +.068759 [−.096979, +.249068] | +.038196 [−.060645, +.156130] |
| Retention minus local | +.046986 [−.218158, +.318692] | −.036561 [−.221710, +.171601] |
| Other-word style minus local | −.021773 [−.364729, +.255476] | −.074757 [−.300255, +.134628] |

No law beats both rivals by .02 with positive lower endpoints in both
recordings. Observed same-line agreements total 30 ZL and 80 IT. Expected
totals for LOCAL, STYLE and RETAIN are 28.400, 28.306, 30.197 in ZL and
78.519, 79.771, 84.834 in IT. They are pooled diagnostics, separate from
the score decision. Scores condition on the exact cell q total, flank
contexts, roles, per-line slot counts and, for the two style laws, other-base
marks. These are conditional scores for overlapping cell observations.

## Reproduction and limits

Exact allocation masses, moments, slot identities, and group draws agree.
Maximum numerical audit difference 1.111e-16. Production 1.243 s and audit
1.908 s, under 82 MB. Four exact E1248 derived TRAIN passes consumed and
closed. No protected, raw, image, network, old endpoint or retry. The original
owned check that conflated count-vector probability with labeled allocation
weight was preserved and corrected before native execution. E1110, E1248 and
E1250 remain intact. No q interpretation, historical mechanism, language,
certified intermediate breakthrough or reading.
