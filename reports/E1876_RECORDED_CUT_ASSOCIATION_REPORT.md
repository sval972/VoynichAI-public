# E1876 - The individual edge signs dominate recorded-cut prediction

## In plain language

We paired a recorded space with a cut inside a word from the same
page. The two candidates had identical widths to the left and right.
We asked which candidate was the recorded space, using only the signs
directly beside the cut. One model used the frequencies of the two
signs separately. Others also used how often they appear together.

The separate sign frequencies were enough for about 95 to 96 percent
accuracy. Adding association gave a small improvement in complete
binary scores, but it missed the threshold when a single manuscript
group was removed. The tested associations by themselves were much
weaker. Next test whether the association can add evidence when a
true space is deliberately removed from a known historical edition.

## Frozen evidence

**RECORDED_CUT_OPEN**. The shared width match retains 1,047 assignments
across 69 pages and 38 groups in ZL and 3,270 across 85 pages and
44 groups in IT. Unused gap/inner opportunities are 3,184/10,149 and
7,568/23,643. Means weight pages within groups and groups equally.
Scores are bits per assignment, with 2,000 group draws.

| Contrast | ZL [range] | IT [range] |
|---|---:|---:|
| MARG minus chance | +.85415 [.76982,.91095] | +.85096 [.80499,.88971] |
| H_AUG minus MARG | +.03466 [-.00175,.08498] | +.02822 [.00749,.05191] |
| FULL minus MARG | +.04383 [.00456,.10042] | +.02979 [.00651,.05721] |
| H minus chance | +.08796 [-.07314,.22546] | +.07322 [-.00498,.15641] |

Minimum deletions for H_AUG versus MARG are +.01452 and +.02067.
For FULL versus MARG they are +.02180 and +.02196. Both increment
rules require every deletion above .025. The small-gain equivalence
rule also misses because upper endpoints extend beyond .025.
MARG's gain over chance passes in both witnesses.

| Model | ZL accuracy | IT accuracy |
|---|---:|---:|
| MARG | .96147 | .95297 |
| FULL | .96661 | .96077 |
| H alone | .64298 | .66592 |
| H_AUG | .96484 | .96488 |

Ties receive half credit. These are recorded labels in strict
transcriptions. Strong cut classification from the edge signs
does not authenticate original gaps. The experiment supplies
piece widths only through the exact matching rule.

## Audit and closure

Independent AUDIT_PASS, maximum difference 2.22e-16. Producer
3.35 seconds and auditor 3.51. Both exact E008 TRAIN passes
closed. No historical, raw, protected, images or outside input.
[Protocol](../experiments/E1876_RECORDED_CUT_ASSOCIATION_PROTOCOL.md)
and closure.
