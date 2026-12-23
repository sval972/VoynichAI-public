# E1785 — A limited historical contrast in the exact-copy edit deficit

## In plain language

We tested the same model in the Voynich manuscript and
a known historical text, using matching length, page cap
and word probability rules. We let the exact-copy model
choose enough links to meet the actual exact-repeat rate
in each reading, then checked whether it could reach the
one-edit rate.

The Voynich gap is much larger. The historical model
also underestimates one-edit neighbors at its point bound,
but by less than the same absolute tolerance. The result
distinguishes the size of the gap in this particular
comparison. It does not establish that ordinary writing
has no such gap. Next hold each page's full word inventory
fixed and test the arrangement of near neighbors directly.

## Evidence and limits

The native neutral aligned cohort is identical in both
views. It has 39,259 pairs, 976 exact matches and 2,362
one-edit matches in 35 groups. The historical readings
each retain 238,100 pairs in 123 page events. The
facsimile has 1,572 exact and 1,101 edit matches. The
diplomatic reading has 1,634 exact and 930 edit matches.

| Reading | Observed one-edit rate | Exact-copy upper | Observed minus upper | Full and deletion gaps |
| --- | ---: | ---: | ---: | ---: |
| Native aligned, both | .056759 | .015404 | .041354 | [.031970,.043063] |
| Historical facsimile | .004578 | .000526 | .004052 | [.003845,.004090] |
| Historical diplomatic | .003867 | .000491 | .003375 | [.003256,.003407] |

The frozen .005 margin gives robust native excess and
open historical capacity throughout both literal readings.
All observed historical rates exceed their point upper
bounds. The difference in absolute residuals under this
design does not calibrate the relative residuals or
generalize to other texts, genres, languages or page
layouts. This is a role-neutral codepoint comparison
separate from E1784's atomic, same-role result.

Byte-identical AUDIT_PASS. Two E008 derived TRAIN and
two E013 paired historical passes closed. Producer
27.02 s and auditor 28.77 s, under 292 MB. No protected,
original source or outside access. No meaning or
certified intermediate breakthrough.
[Protocol](../experiments/E1785_HISTORICAL_ONE_EDIT_CAPACITY_CONTROL_PROTOCOL.md)
and closure.
