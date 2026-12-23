# E1789 — The cross-line edit path has no joint placement decision

## In plain language

We found groups of three distinct words on different lines. In each
group, one word differed by one edit from both others, and the other
two differed by more. We supplied the three words and tested which
line got the word related to both others. The local model expected
that word to sit closer to both of its relatives.

The ZL EVA comparison had enough examples but only 18 physical
groups, two short of the frozen requirement. In IT, where there
was enough support, the local model did slightly better than
independent slot preferences and worse than equal placement odds.
The tested locality rule earns no joint decision. The earlier
finding of extra one-edit relatives still stands. The next
study will ask whether those relatives share a particular
spelling component more often than the edit models predict.

## Frozen outcome

**UNASSESSABLE**, independent **AUDIT_PASS**. Support requires
60 cases and 20 physical groups in all four panels. Values are
equal-group bits per eligible three-word path, with paired ranges.

| Reading and units | Cases / groups | Middle hub | Local minus position | Local minus equal odds |
| --- | ---: | ---: | --- | --- |
| ZL EVA | 440 / 18 | 149 | Below group gate | Below group gate |
| ZL STA1 | 567 / 20 | 195 | −.00593 [−.01932,+.00508] | −.13944 [−.41970,+.06461] |
| IT EVA | 6,017 / 28 | 2,166 | +.00709 [−.01963,+.02984] | −.18687 [−.30715,−.06266] |
| IT STA1 | 7,716 / 29 | 2,793 | +.00911 [−.01384,+.03087] | −.18182 [−.30582,−.06939] |

The test conditions on all three words, their relatedness and their
layout. It leaves the rate of forming such triples, actual writing
order and other forms of sequential dependence open. Retained-line
rank is a proxy for physical spacing, and the related witnesses are
not independent replications.

The first entrypoint failed a checksum check before either native
phase due to a missing import. The original failure is retained.
The corrected source-free check passed at freeze
`eacc1ffae822360bead22d3ab23477f24ddc87c1`. The two TRAIN passes
then closed without a native rerun. Producer and auditor took
35.20 and 14.17 seconds, respectively, under 111 MB, with maximum
audit delta 7.64e−14. [Protocol](../experiments/E1789_EDIT_PATH_PLACEMENT_PROTOCOL.md)
and closure.
