# E1802 — The open edit rate alone leaves both mechanisms in range

## In plain language

When two words are each one edit from a center, they can be
identical, one edit apart, or farther apart. A shared one-site
spelling family can produce the first two relationships.
Independent words and disjoint edit links can also produce
the third, which we call open.

We found 16,616 open cases in EVA and 19,627 in grouped STA1.
The open rate stays within the frozen tolerance of both
mechanisms in every comparison. That test gives each mechanism
freedom to match this rate alone. Next fit both mechanisms on
other groups using pair data and test whether they predict the
complete leaf category on the held groups.

## Frozen evidence

**OPEN_WEDGE_BOTH_CAPACITIES_OPEN**, byte-identical **AUDIT_PASS**.
Each panel has 4,485,435 eligible center contexts in 36 physical
groups. The EVA double hits split into 11,440 equal, 5,190
one-edit and 16,616 open leaf pairs. The STA1 counts are
11,687, 5,589 and 19,627. All support gates pass.

| Witness and units | Observed open rate | Static upper limit | True disjoint interval |
| --- | ---: | ---: | --- |
| ZL EVA | .001947 | .001344 | [.000863,.005529] |
| ZL STA1 | .003052 | .002395 | [.001553,.008084] |
| IT EVA | .001947 | .001913 | [.001221,.006940] |
| IT STA1 | .003052 | .003432 | [.002217,.010271] |

The observed rate exceeds the ZL static limits at point,
with largest full or deletion gaps .000669 and .000754
under the .001 tolerance. The IT EVA full point gap is
.000033 and the IT STA1 point is inside its static interval.
Both disjoint intervals include the observed full rates.
All 148 classifications remain open within tolerance.
Each dynamic interval concerns just the open rate, so it
does not construct one law matching the other three targets.

Both exact derived E008 TRAIN passes closed. Producer
44.67 seconds, auditor 58.67 seconds, under 146 MB. The
same adaptive TRAIN and related transcriptions limit inference.
[Protocol](../experiments/E1802_OPEN_EDIT_WEDGE_PROTOCOL.md)
and closure.
