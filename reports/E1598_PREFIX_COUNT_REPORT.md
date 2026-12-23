# E1598 — Too few two-word cases distinguish previous-word context

## Plain-language account

We tested whether words that occur earlier in the same line could help
choose between one word and two in an ambiguous span. One forecast could
reuse spellings from the earlier part of the line. A second used spellings
elsewhere on the same page. Both got the same small reuse probability, and
they could use it only for lengths available in both places. The earlier
forecast that ignored both sources served as a third comparison.

The same-line forecast differed from both alternatives in 182 one-word
cases across 19 manuscript groups. It differed in only seven two-word
cases across three groups. This fell short of the required eight two-word
cases in six groups. We preserved the individual forecasts and stopped
before comparing their accuracy. The result leaves the question about
the usefulness of earlier words unresolved. The next study should use
a different manuscript observable with more opportunities to distinguish
its explanations.

## Frozen result and verification

`UNASSESSABLE_PREFIX_COUNT_CONTEXT_SUPPORT`, exact `AUDIT_PASS`, freeze
`3bb2f3daa0ca09ffce2e57a0579485d51fbabd64`. Both phases retain all 1,073
one-word spans from 41 groups and 23 two-word spans from 11 groups, with
their original masks and separate grouped representations. The fixed
admission requirement for ones was 30 cases and 12 groups. No native
score contrast, group draws or aggregate ranks were computed. The 1/128
mixture strength, matched shape rule and eligibility gate stay fixed.
This is a support failure for the exact comparison, with no evidence
favoring a production mechanism or certifying a breakthrough.

Producer and auditor complete payloads have identical hashes. The phases
took 1.846 and 2.571 seconds with peak working set below 107 MB. All four
derived TRAIN passes are closed. No raw, image, protected or external
access. The first invented fixture omitted a prefix-empty scored span,
so its assertion correctly failed. Its original receipt and source are
preserved. The corrected fixture passed before registration and the native
passes were run once each.
