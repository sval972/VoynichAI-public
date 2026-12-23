# E1746 — Too few difficult recorded cuts to test the page cue

## In plain language

We hid a recorded space and offered two ways to split the same
letters into the same pair of word lengths, in either order.
The fresh spelling model usually preferred one cut strongly.
Too few pairs were close enough for the other models to make
a meaningful comparison under the rule we set in advance.
The available diagnostics give no positive sign that examples
from the same page help in this narrow task.

This leaves the usefulness of the cue for genuinely ambiguous
spacing open. The test supplied the two lengths and considered
only recorded cuts. It provides no basis for changing a
transcription. We are closing this test and moving to a different
question about whether earlier examples transfer across line roles.

## Frozen evidence

UNASSESSABLE. The ambiguity gate requires 150 pairs in 15
groups in each view. The sensitivity gate requires 50 pairs in
10 groups. Pair totals and group counts are:

| View | Comparable | Ambiguous | Sensitive |
| --- | ---: | ---: | ---: |
| ZL | 1,669 / 35 | 50 / 19 | 30 / 13 |
| IT | 4,472 / 40 | 141 / 31 | 83 / 22 |

Diagnostic PAGE minus EQUAL on the ambiguous panel is −.11823
[−.23003, −.01565] ZL and −.07116 [−.15509, −.00778] IT bits.
PAGE minus COMPANION is −.09421 [−.30697, .05718] ZL and
−.07081 [−.16129, .00499] IT. These are under-supported contrasts
from the registered diagnostic ledger. The all-comparable
PAGE minus EQUAL points are also negative, −.00451/−.00614.
The support decision remains the registered outcome.

AUDIT_PASS, maximum delta 3.908e−14. Producer 17.20 s, auditor
18.74 s, under 125 MB. The full invented pipeline recovered the
planted page-specific cut advantage. Two exact TRAIN passes
closed, with no protected, raw, image or outside access.
No intermediate breakthrough.
[Protocol](../experiments/E1746_MATCHED_MASKED_SPACE_PROTOCOL.md)
and closure.
