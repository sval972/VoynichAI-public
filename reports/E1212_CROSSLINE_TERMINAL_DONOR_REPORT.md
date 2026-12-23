# E1212 — Too few verified three-line chains for the cross-line repeat test

## Plain language

We wanted to learn whether the last word of the immediately preceding
line predicts a repeat better than the last word two lines back. That
comparison needs three verified consecutive lines. We first counted
eligible chains using existing line identities and verified links.

ZL had 70 eligible triples, short of the preset minimum of 80. IT had
744. We stopped before scoring any word matches because the test
required enough eligible chains in both transcriptions. This result
leaves cross-line carry unresolved. The next study will compare two
predictions about how glyph spelling changes within a word, using
eligible positions in individual words.

## Frozen outcome

Freeze `4ccb1d6628`, `UNASSESSABLE_GEOMETRY`, independent `AUDIT_PASS`.
All counts below reflect the intersection of audited links with the
admitted E1198 cohort. A second implementation walked forward through
each verified chain and reproduced every eligible identity.

| Witness | Joined links | Eligible triples | Physical groups |
| --- | ---: | ---: | ---: |
| ZL | 221 | 70 | 24 |
| IT | 1,059 | 744 | 40 |

The gate required 80 triples and 15 groups per witness. The cutoff is
a prospective readiness rule, with no claim about the statistical power
of 70 triples. Eight numeric passes closed and eight reserved spelling
or model passes were retired unopened. Five source-free checks passed.
The producer and auditor took about .32 and .25 seconds. No new result
about word recurrence, language or meaning follows. Preserve the exact
closed cohort and gate. See the [protocol](../experiments/E1212_CROSSLINE_TERMINAL_DONOR_PROTOCOL.md),
results and closure.
