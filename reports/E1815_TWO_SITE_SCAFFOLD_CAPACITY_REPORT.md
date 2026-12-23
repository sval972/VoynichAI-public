# E1815 — Complete two-site families miss all full pair comparisons

## In plain language

We tested a shared spelling pattern with two variable
positions. Each position could take either of two
symbols, giving four complete spellings. We let the
model use any number of these families that the known
word probabilities could support.

The model could not reproduce exact and one-edit rates
together in any full comparison. Two deletions in the
IT EVA comparison restored a construction. Next remove
the word-probability packing limit and allow biased
choices at the two sites. That will distinguish a
shortage of available spelling families from a
restriction of the two-position rate pattern itself.

## Frozen evidence

**MIXED_TWO_SITE_CAPACITY**, byte-identical **AUDIT_PASS**.
All 148 comparisons retain the E1798 cohort and support.
Four-form packing uses exactly the supplied marginal.
All 120 cell packing optimizations return proposals
with exact allocation and price certificates.

| Reference and units | Pair obstructions | Double-edit obstructions | Constructions | Full separator gap |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 37 | 0 | 0 | .009478 |
| ZL STA1 | 37 | 0 | 0 | .017731 |
| IT EVA | 35 | 0 | 2 | .001394 |
| IT STA1 | 36 | 1 | 0 | .006313 |

IT EVA constructions omit f11 or f56. The IT STA1 f11
deletion matches the pair rates and misses double edits.
The full certificates penalize exact matches and favor
one-edit matches. The productive-mass upper endpoints
reach .283814 and .416741 in ZL EVA and STA1, and
.336274 and .476503 in IT. These maxima concern
individual fitted cells. None alone determines the
group-balanced comparison.

The result limits this fixed-marginal family with
uniform choices within complete two-site states.
It leaves different state laws, static page vocabularies,
and historical meaning open.

Freeze `c0e13325f0b2b46384da00c7ddd1df804c463ea4`.
Four exact derived and authored TRAIN passes closed.
Producer 15.14 s, auditor 22.78 s, under 149 MB.
[Protocol](../experiments/E1815_TWO_SITE_SCAFFOLD_CAPACITY_PROTOCOL.md)
and closure.
