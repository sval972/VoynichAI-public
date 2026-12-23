# E1282 — More prior appearances did not reliably predict reuse

## Plain language

We asked which earlier word a model should favor when it
predicts a reuse. All three versions assigned exactly the
same total probability to reusing any earlier word. One
favored words that had appeared more often, one treated
each earlier spelling equally, and one favored spellings
that the baseline already considered likely. Each version
saw only the part of the line before the word it predicted.

Both transcriptions had enough examples for the comparison.
The frequency model improved slightly on equal weighting in
IT, by less than the preset practical margin. ZL was uncertain.
The frequency model also did not reliably beat the version
that favors likely spellings. The audit reproduced all three
comparisons. These results leave the best allocation unresolved.
They do not say whether the total reuse probability is correct.

## Frozen evidence

Freeze `05d9a0886b`, `UNRESOLVED`, independent `AUDIT_PASS`.
Scored 489 ZL and 1,295 IT prefixes with unequal counts among
at least two distinct prior words. They span 33 and 38 physical
groups. The actual target was reused in 37 and 104 cases across
12 and 23 groups. Every eligible prefix was scored, including
the unseen targets with exactly equal probabilities.

| Contrast, bits per eligible target | ZL mean [95% group range] | IT mean [95% group range] |
| --- | ---: | ---: |
| COUNT minus TYPE | +.00150 [−.00471, +.00759] | +.00863 [+.00044, +.02011] |
| COUNT minus LEX | +.01356 [−.00819, +.04429] | −.00066 [−.03142, +.03314] |
| TYPE minus LEX | +.01206 [−.00914, +.04095] | −.00929 [−.04719, +.02638] |

No law clears the .01-bit margin and positive lower ranges
against both rivals in both views. The COUNT–TYPE upper
range in ZL is below .01 for this specific score and population.
The fixed 1/12 copy mass, paid prefix, frozen spelling fit,
and related adaptive TRAIN transcriptions limit the claim.
No language, reading or intermediate breakthrough follows.

Four owned checks and both actual metadata preflights passed.
Four derived TRAIN frame and eight numeric passes closed.
Producer 5.78 seconds, auditor 5.74. Next consider a distinct
temporal prediction, prioritizing recent versus older types
at equal total reuse mass and equal concentration. E1207's
single immediate-versus-two-back donor comparison remains
closed. See [protocol](../experiments/E1282_COUNT_WEIGHTED_REUSE_PROTOCOL.md)
and closure.
