# E1813 — The edit bound stays open on previously omitted uncertain tails

## In plain language

We tested pairs of lines where at least one line had been
left out of the strict comparison because its word breaks
were uncertain. That line could use either recorded ZL
spacing policy or the IT tail. Each pair could choose
readings independently, even if those choices conflicted
for a line used in several pairs.

We admitted 425 new lines, with more than 120,000 pairs
guaranteed across the choices. The recorded whole-policy
choices still had positive point estimates, but the
relaxed bounds crossed zero. The earlier strict-tail
finding remains intact. We cannot carry it over to these
new pairs using this bound. Next check whether consistent
choices for each complete line can reach the same result.

## Frozen evidence

**NEW_UNCERTAIN_TAIL_COPY_CONSTRAINT_OPEN**, **AUDIT_PASS**.
All support gates pass. There are 679 common strict loci
and 425 newly admitted uncertain tails. Of the checked
uncertainty records, 41 differ in their opening boundary
and 56 have fixed tails after the other exclusions.
All scored pairs touch a new locus. Each panel has 41
physical groups, 120,130 guaranteed opportunities and
193,854 as a relaxed upper count.

| Fixed law and representation | Relaxed lower mean | Relaxed upper mean | All-IT witnessed mean |
| --- | ---: | ---: | ---: |
| ZL literal | −.000615 | +.064914 | +.040207 |
| IT literal | −.011177 | +.054308 | +.029432 |
| ZL joint equivalence | −.007903 | +.053547 | +.020370 |
| IT joint equivalence | −.019508 | +.042100 | +.008834 |

Both whole-policy ZL witnessed series are retained in
the archive. The bounds optimize score per eligible pair
with exact changing denominators. Their independent line
pair choices need not be globally consistent, so the open
interval supplies no construction for exact copying.
The interpretation remains conditional on both fixed
word laws and the recorded complete tails.

The two earlier invented fixtures gave a singleton
reference cell in the joint representation. The initial
diagnosis was too broad because the literal fixture did
have guaranteed pairs. Both versions are retained. The
third fixture exercised positive opportunities in both
representations before freeze.

Freeze `a7a5210d7a74bb30f090a01798b84c64c6be1d90`.
Both exact E008 derived TRAIN passes closed. Producer
27.56 s, auditor 28.45 s, under 120 MB, maximum audit
delta 1.39e−17. [Protocol](../experiments/E1813_NEW_UNCERTAIN_TAIL_COPY_BOUND_PROTOCOL.md)
and closure.
