# E1728 — Independent optional doubling creates the three-part pattern in known writing

## In plain language

We gave a letter in a known historical text a hypothetical
second written form. Each occurrence of its run could use one
or two marks per original letter, with a fixed 70% chance of
the double form. We compared choosing separately for each word
with choosing once for a whole line. Both versions gave each
individual run the same probabilities.

For n, independent choices produced sharp stopping and enough
different run lengths at the same scaffold, both on the page
and within a line. That happened in every draw in both historical
editions. Line-shared choices met the first two thresholds and
preserved the original absence of within-line conflicts. The
three measures can therefore distinguish the two allocation
rules on this control. They cannot establish a historical
decoding, since a simple invented representation can reproduce
all three on known writing.

Next check a prediction the three thresholds leave open. If
the choice doubles an entire run, a source triple can appear
as three or six marks. If each letter makes its own choice,
triples compete with four and other longer outputs. These
explicit predictions can be tested against the manuscript's
full run-length counts without assuming a source vocabulary.

## Frozen evidence

`THREE_WAY_CAPACITY`. The exact derived input contains 59,158
accepted source events and 4,068 preserved exclusions. All
source projections and choices retain both editorial readings.
Thresholds are D ≥ .40, page floor ≥ .15 and supported line
floor ≥ .15. A comparison must pass in at least 32 of 39 draws
per view. The table shows medians and frozen passing counts.

| Letter and encoder | View | D | Page floor | Line floor | Page / three-way draws |
| --- | --- | ---: | ---: | ---: | ---: |
| n WORD | facs | .48972 | .23469 | .21287 | 39 / 39 |
| n WORD | dipl | .44904 | .22708 | .21656 | 39 / 39 |
| n LINE | facs | .48524 | .22602 | .00000 | 39 / 0 |
| n LINE | dipl | .44776 | .21509 | .00000 | 39 / 0 |
| l WORD | facs | .39129 | .22328 | .21622 | 7 / 6 |
| l WORD | dipl | .39506 | .22165 | .21622 | 10 / 9 |
| l LINE | facs | .39314 | .21183 | .00000 | 12 / 0 |
| l LINE | dipl | .39503 | .21306 | .00000 | 13 / 0 |

For n the two views retain 7,653 and 6,627 runs. Their 202
and 157 repeated line-cell occurrences support the line test.
Line-shared scaling preserves the original line floor exactly
because multiplying all widths on one line is one to one.
The median minimum word-only decoding errors for n are one
in facs and 33 in dipl for both encoders. This is a finite
frequency-weighted bound without context, based on actual
collisions in the constructed examples. No manuscript source
or writing mechanism was fitted. No language or certified
intermediate breakthrough.

## Verification and closure

`AUDIT_PASS`, byte-identical complete payloads. Full historical
phases took 23.66 and 22.50 seconds and stayed under 248 MB.
Two exact derived historical passes closed. No raw edition,
protected or manuscript data, image, outside source or retry.
[Protocol](../experiments/E1728_OPTIONAL_WIDTH_ALLOGRAPH_PROTOCOL.md)
and closure.
