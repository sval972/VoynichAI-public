# E1248 — The preceding-y association survives exact line conditioning

4 November 2026. Cycle 35 block 4. Freeze `fb39859438`.
`LOCAL_SWITCH_SUPPORTED`, independent `AUDIT_PASS`.

## Plain-language account

Words written with an initial q are more common after words ending in y.
We asked whether this happens simply because some lines use more q than
others. The comparison kept the number of q words on each line fixed.
It also kept the number of q versions of each otherwise matching word
fixed for the same page and line position class. We then counted how
many of the remaining possible assignments would place q after y.

In both transcriptions, the observed words placed q after y more often
than the line-and-spelling explanation predicted. A rule that gives q
twice the odds after y also predicted these assignments better than
either equal odds or half the odds. This narrows the explanation for
these comparisons. The effect could still arise from another property
of adjacent words. The useful next question is whether an equally
specified rule tied to the following word can account for the pattern.

## Evidence

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Eligible word slots | 4,917 | 11,766 |
| Slots in components where the score can change | 62 | 163 |
| Score-variable components | 14 | 17 |
| Physical groups with score-variable components | 8 | 11 |
| Components over the computational cap | 1 | 8 |
| Observed q after y in score-variable components | 26 | 62 |
| Expected q after y under the reference | 19.500 | 51.175 |
| Observed minus expected | +6.500 | +10.825 |
| Holm-adjusted upper tail | .007246 | .00003606 |
| Log₂ likelihood ratio, twice the odds vs equal | +4.846 | +8.679 |
| Log₂ likelihood ratio, half the odds vs equal | −8.119 | −12.953 |

The null permits an arbitrary additive line effect and an arbitrary
additive effect for each page, stripped spelling and role. Conditioning
on both margins eliminates those nuisance terms. The result goes beyond
E1110 by making line propensity part of the reference and testing the
neighbor term. Forced slots and components with constant scores contribute
no directional evidence. The cap depends only on the conditioned margins.
The estimates cover the admitted components, with no extrapolation to
the nine over-cap components. Twelve ZL and 108 IT lines were excluded by
the inherited frame rules. There were no empty stripped bases.

The producer counted assignments by line choices. The auditor enumerated
spelling-cell choices using the separate source segmentation path. All
four output hashes and the receipt identities were verified. The exact
results and complete dispositions are retained. Four derived TRAIN frame
passes are closed.

These are related transcriptions of adaptively reused training pages.
The result rules out the specified line-and-form-only law for the
informative components under the model assumptions. It does not establish
causal direction, language, or a reading. Independent confirmation and
the broader novelty checks remain outstanding, so no intermediate
breakthrough is certified.
