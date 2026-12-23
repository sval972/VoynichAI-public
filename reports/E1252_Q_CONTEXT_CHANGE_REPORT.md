# E1252 — Context-aligned q switching differs between transcriptions

4 November 2026. Cycle 36 block 3. Freeze `2021af7359`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

We compared repeated spellings on different lines where one occurrence
followed a y-ending word and the other did not. The comparison held the
overall q count in each context fixed. This leaves the known preference
for q after y in place and asks whether the choices for particular
repeats were linked beyond that preference.

IT showed more switches that put q on the occurrence after y than
independent placement predicted. ZL showed no such excess. The rule
that favors retaining q status fit worse than independent placement
in both. The frozen decision required both transcriptions to agree, so
the result leaves coordinated switching unresolved.

Next check whether the transcriptions contribute the same repeat
opportunities and whether the difference comes from shared locations
or from links that are eligible in just one transcription. That is a
diagnosis of the discrepancy, with the original result held fixed.

## Frozen results

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Eligible cross-line links with changed context | 259 | 944 |
| Retention-variable cells / physical groups | 30 / 11 | 94 / 18 |
| Switch-variable cells / physical groups | 24 / 10 | 78 / 15 |
| Retentions observed / expected | 33 / 31.685 | 98 / 115.537 |
| Context-aligned switches observed / expected | 19 / 19.550 | 103 / 89.339 |
| Holm-adjusted upper tail, retention | 1 | 1 |
| Holm-adjusted upper tail, switching | 1 | .02554 |
| Retention log₂ likelihood ratio vs local | −1.978 | −30.662 |
| Switch log₂ likelihood ratio vs local | −2.924 | +4.066 |

All four support requirements passed. No cell exceeded the cap. The
observed and expected scores in the table cover the union of cells
variable for either endpoint. An endpoint constant within one of those
cells contributes equally to its observed and expected counts. The
upper tails address excesses only, so the IT retention deficit is
descriptive. The association may reflect transcription, the observed
population, or unmeasured structure. Neither physical copying nor an
underlying linguistic role for q follows from these conditional scores.

The producer used a path recurrence, and the auditor enumerated
assignments at the two exact local counts. Their outputs are
byte-identical by transcription. Both receipts and all four output
hashes were verified. Four new E1248 TRAIN output-ledger passes are
closed. The sources are related transcriptions of adaptively reused
TRAIN pages. No intermediate breakthrough is certified.
