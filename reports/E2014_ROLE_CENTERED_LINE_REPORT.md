# E2014 — The same spelling shift at every line position misses ZL

## In plain language

We tested whether a page-wide influence affects familiar
spellings equally at the start, middle and end of a line.
We took the spelling difference between the middle and
the two ends on each eligible line. Then we measured
whether those differences point in the same direction
on separate lines of the same page.

If an influence shifts all three positions equally,
the differences should average to zero. A shared influence
that changes the positions differently can give a positive
average. The more conservative ZL transcription gives a
clear positive average under the assigned probabilities.
The IT estimate is positive too, with enough uncertainty
to allow zero. Incorrect baseline spelling probabilities
could also produce a positive average. The evidence
changes which models can use these assigned probabilities,
and leaves the broader role-specific model viable.

## Frozen evidence

Both witnesses pass the 250-pair and 20-group coverage
gates. Within a physical group, parity parts are weighted
by eligible line-pair counts. Across groups, each group
gets equal weight. The contrast is scaled per thousand.

| Witness | Eligible lines | Distinct line pairs / groups | Mean | Group interval | Deletion range | Decision |
|---|---:|---:|---:|---|---|---|
| ZL EVA | 221 | 331 / 21 | +16.395 | [+5.104,+29.893] | [+12.508,+17.642] | Positive |
| IT EVA | 741 | 3,137 / 38 | +7.667 | [−5.145,+24.956] | [+.999, +10.202] | Open |

The interior/interior, two mixed and edge/edge additive
terms are +7.721, −1.219 and +9.893 in ZL. They are
+6.022, −8.693 and +10.337 in IT. All are descriptive
and use the exact same pairs. Neither witness supplies
a negative result that would exclude a general stationary
role-specific probability model with conditionally
independent lines. A role-common shift at the assigned
centering is excluded in ZL only. The two transcriptions
differ in complete-line coverage, so this is no test of
a difference between underlying manuscripts or scribes.

## Audit and next decision

Both exact outputs agree byte for byte at
`ff09e535c583948a83e562734bfe2ece1d668b1a09b7ea17bb4d5408ede9ea25`.
Output-only verification reconstructed the original
183 page records, 252 held parts, 3,732/11,104 familiar
slots, complete-line counts, exact group rates, deletions,
decision flags and intake receipts. The two phases
took 77.43 and 74.24 seconds, below 102 MiB. Both
strict TRAIN passes close at freeze
`82e9e10a7ac3a5af99d5e000a70eb67cc7093b2c`. The first invented run failed strict parsing
because the invented rendering had an invalid unit code.
Its original trace and fixture survive. The corrected
fixture passed both phases and 34 regressions. No native
retry, extra source read, other data role, image or outside
source entered the comparison.

Next test the geometry of whole-word wrapping. If the
line limit is fixed across a short run, every completed
line must fit and adding the next line's first word
to its predecessor must overflow. A constraint over the
actual adjacent lines can assess that requirement without
guessing one average width or reopening old image scopes.
No independently confirmed breakthrough or language
evidence follows from the present study.

[Protocol](../experiments/E2014_ROLE_CENTERED_LINE_PROTOCOL.md) |
Closure
