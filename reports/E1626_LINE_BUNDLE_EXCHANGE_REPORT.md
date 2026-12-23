_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1626 — Few line positions distinguish moving whole words from moving pieces

## In plain language

We asked whether words repeat more when their grouped pieces stay
together. Within each line, both comparisons could exchange words
only between positions with the same ordered piece lengths, line
role and edge marks. One comparison moved the whole word. The
other moved each column of pieces separately, keeping the same
pieces available at each position.

The two methods rarely gave different odds. Only the all-pair
substitution comparison in IT had enough support to score, and
its range includes zero. The audit agreed. There is no joint
decision about exact repetition, near matches or adjacency.
This leaves the question open at these detailed controls.

The study kept each line's original pieces and therefore cannot
identify historical units or explain how the inventory arose.
Park the same-line comparison at its frozen support. The next
cycle asks whether grouping has special predictive value beyond
a matched placement of artificial boundaries.

## Frozen support and closure

`LINE_BUNDLE_EXCHANGE_DECISIONS`, `AUDIT_PASS`, freeze
`c2b94098861028f2540a3111bb9f03c21167bb82`. Counts below are
pairs whose exact BUNDLE and SPLIT probabilities differ.

| View and event | All pairs / groups | Adjacent pairs / groups |
| --- | ---: | ---: |
| ZL exact repeat | 60 / 10 | 18 / 8 |
| IT exact repeat | 149 / 14 | 42 / 12 |
| ZL one substitution | 66 / 11 | 19 / 8 |
| IT one substitution | 178 / 15 | 46 / 12 |

The thresholds were 100 pairs in 15 groups overall and 60 in
12 groups for adjacency. Eligible denominators are 955/2,640
all pairs and 219/572 adjacent. All pairs preserve the BUNDLE
event count exactly. The supported IT all-pair substitution
BUNDLE−SPLIT difference is +1.934594 per 1,000 with descriptive
range [−4.191786,+8.675278]. No score on other unsupported cells
and no joint effect. All 2,257 line identities retained.

Maximum audit difference 5.329e-15. Producer 1.67 s, auditor
1.99 s, both below 115 MB. Two exact TRAIN passes closed.
The design was chosen before E1625 and used no protected outputs.
replay, retry or certified intermediate breakthrough.
