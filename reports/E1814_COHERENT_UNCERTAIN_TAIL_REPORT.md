# E1814 — Consistent tail choices remove the score surplus under one law

## In plain language

The earlier calculation allowed different pairs to choose
different readings of the same line. This time we gave
each line one recorded tail throughout every pair that
uses it. We then replayed every choice under both
reference laws.

One assignment brings the ZL-based score within the
required tolerance, including after removing any one
group. The same choices put the IT-based score below
the tolerance band. This shows that consistent recorded
choices can remove the one-law score surplus on the
expanded uncertain-tail cohort. The construction concerns
one score and does not supply a complete copy mechanism.

Next test a different mechanism on the established
strict cohort. Ask whether a shared spelling family
with two independently variable positions can reproduce
exact, one-edit and double-edit rates together.

## Frozen evidence

**COHERENT_ONE_LAW_SCORE_WITNESS**, **AUDIT_PASS**.
The cohort reproduces 425 new loci and 120,130 guaranteed
opportunities across 41 groups. No contributing group
is removed. All calculations use the joint E1809 spelling
equivalence and separately fixed reference marginals.

| Reference | Independent-pair lower mean | Line-consistent certified lower mean | Replayed MIN_ZL mean | MIN_ZL deletion range |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | −.007903 | −.000449 | +.001024 | [−.000551,+.002801] |
| IT EVA | −.019508 | −.011911 | −.010407 | [−.012035,−.008362] |

The ZL witness falls within the frozen ±.005 band in
full and all deletions. None of the three constructed
assignments does so under both laws. The lower
certificates constrain every coherent assignment and
do not certify its exact minimum. Seventy-two of 82
solver calls return proposed potentials. Ten hit a
solver limit and retain the independent-pair floor.
All witnesses are replayed with exact arithmetic.

The first full invented fixture covered only 15 groups.
It is preserved. A broader invented fixture reached
all 45 groups and passed before the native freeze.
The result leaves the strict-tail findings intact.
It cannot choose the correct segmentation or historical
word law, or establish a language or meaning.

Freeze `95703c1b300538451874040964f52a2f1772fe8a`.
Both exact E008 derived TRAIN passes closed. Producer
28.69 s, auditor 30.98 s, under 156 MB, maximum delta
3.47e−18. [Protocol](../experiments/E1814_COHERENT_UNCERTAIN_TAIL_PROTOCOL.md)
and closure.
