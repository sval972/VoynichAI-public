# E1308 — A second attested spelling route gives uncertain predictive gain

4 November 2026. Cycle 47 block 3. Freeze `31cc32124e`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

If two spellings differ in two places, there are two ways to go
from one to the other by changing a sign at a time. We asked
whether seeing both intermediate spellings on earlier lines
helps more than seeing just one. Every model received the same
donor word, target length and preceding glyph. The comparison
considered only possible targets with at least one route.

Giving extra weight to two routes improved prediction when all
pairs counted equally. The advantage disappeared when each leaf
group counted equally, the decision rule fixed before the test.
There were more two-route pairs than the local baseline expected
in both transcriptions, but that surplus did not give a reliable
prediction gain across groups. The evidence leaves both an
additive route law and a rule where one route suffices plausible
under these conditions.

These are previously studied training leaves. The comparison
does not establish a writing process, language or reading, and
it meets no intermediate-breakthrough standard. A more direct
test of a sequential process would keep the earlier donor fixed
and compare candidate intermediates on earlier and later lines
of the same page. Later spellings can serve as a retrospective
control for shared vocabulary. Check feasibility and prior
coverage before registering that test.

## Frozen evidence

| EVA view | Pairs with at least one route | Groups | Mutable one / two routes | Observed / expected two routes |
| --- | ---: | ---: | ---: | ---: |
| ZL | 430 | 20 | 95 / 69 | 69 / 50.88 |
| IT | 3,373 | 34 | 937 / 440 | 440 / 333.44 |

| Contrast, bits per pair | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| ADDITIVE minus SATURATED | −.00217 [−.03203, +.02406] | −.00422 [−.01983, +.01194] |
| ADDITIVE minus SINGLE | +.02449 [−.03217, +.07718] | +.01716 [−.01403, +.04987] |
| SINGLE minus SATURATED | −.02666 [−.05443, +.00032] | −.02138 [−.03859, −.00535] |

The pooled ADDITIVE minus SATURATED scores were +.02041
and +.01102. Both views passed the frozen support and workload
gates. Pairs share donors and targets, so group-level ranges
determine the outcome. No model gained more than .01 bits
against both rivals with positive lower bounds in both views.
Numeric line identifiers specify order for the analysis.

Eleven checks and both preflights passed. The producer took
7.50 seconds and the audit 8.08 seconds. The audit reproduced
all of E1306's starting support and the new eligible pairs,
probabilities and group scores. Four derived TRAIN frame and
eight numeric TRAIN archive passes are closed. See [the protocol](../experiments/E1308_BRIDGE_ROUTE_MULTIPLICITY_PROTOCOL.md)
and the exposure and closure record.
