# E1889 - The stable adjacency deficit is between familiar words

## In plain language

After telling each spelling model which slots contain unfamiliar
words, we counted similar neighbors separately for two kinds of
pairs. The large, consistent shortfall was between two familiar
words. Pairs with an unfamiliar word also had a smaller point
shortfall, but neither model showed it reliably in both
transcriptions.

Familiar pairs account for most of the missing near matches.
That keeps a link between familiar words plausible, even though
the two tested links did not reproduce the rates when they had
to generate familiarity themselves. The next useful test gives
the link the correct labels and asks how many matches the
centered rule can produce while keeping the spelling
probabilities fixed.

## Frozen evidence

**ADJACENCY_ENDPOINT_OPEN.** All support and literal
familiarity checks pass. The familiar-only deficit meets its
secondary joint rule. The primary ANY_NOVEL deficit is open.

| Witness / stratum | Groups / edges | Observed | LABEL MIX median / max | LABEL BASE median / max |
|---|---:|---:|---:|---:|
| ZL familiar only | 43 / 2,560 | .06769 | .03356 / .06332 | .03790 / .05092 |
| IT familiar only | 45 / 7,481 | .06268 | .03511 / .06002 | .03622 / .04462 |
| ZL any unfamiliar | 43 / 1,758 | .01009 | .00359 / .02138 | .00431 / .00989 |
| IT any unfamiliar | 45 / 3,620 | .01190 | .00339 / .01036 | .00360 / .01420 |

For familiar-only edges the group interval for observed minus
average LABEL MIX is [.01293, .04965] ZL and [.01203, .03954]
IT. The corresponding BASE intervals are [.01150, .05053]
and [.01502, .04047]. All four deletion minima are positive.
For edges with unfamiliar endpoints ZL passes only under BASE
and IT passes only under MIX.

With a common denominator in each physical group, familiar-only
edges account for .01891 of the .02160 average pooled MIX gap
in ZL and .01839 of .02148 in IT, approximately 88% and 86%.
The proportions use the average of the same 19 cohorts in each
law. The result concerns recorded spellings at supplied labels,
widths and layout. It does not separate a wrong conditional
spelling distribution from actual dependence.

[Protocol](../experiments/E1889_ADJACENCY_BY_ENDPOINT_FAMILIARITY_PROTOCOL.md)
and closure.

## Audit and closure

Independent AUDIT_PASS, maximum numerical difference 1.78e-15.
Producer 41.6 seconds and auditor 47.8, both below 174 MiB.
Verified both source journals and output hashes. Both geometries,
pooled observed rates and all 76 generated word hashes match the
corresponding E1886 outputs. Both exact TRAIN passes closed.
No protected, raw, historical, image or outside access.
