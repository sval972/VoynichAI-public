# E1991 — Shared spelling seeds with and without edits

## In plain language

A page might favor a few spellings, including small variations of
each one. We tested two precise versions. One shared exact spellings.
The other also emitted spellings one edit away with a fixed rule
that preserves each role's overall word probabilities. Both missed
the observed mix of repeats between line roles. The edited version
did produce extra near repeats, but it made too few insertion and
deletion neighbors relative to exact repeats. Increasing the number
of favored spellings could make three-line repeats weaker. It could
not repair the mix of pair types, because their relative proportions
stay the same. A stronger test can now ask whether related spellings
are assigned to line roles in a way that any identical shared
change would forbid.

## Result

Both exact and edited seeds are EXCLUDED in each witness and jointly.
The exclusion survives every single physical group deletion. The
full outer pair intervals are empty in both witnesses, so the triple
test is unnecessary for this exclusion. In ZL each of the edited
pair targets is individually in range, but no one strength fits
all three. In IT the insertion/deletion lift exceeds the maximum
allowed by the packed marginal overlap even when tested alone.
Other edited kernels remain possible. Neither outcome is evidence
for the meaning of a spelling.

Both phases reproduce the full E1972 cohort and pair totals. The
3,732/11,104 familiar slots make 30,633/220,169 different-role
pairs in 30/42 groups. There are 1,971,440/39,207,472 distinct-line
triple opportunities in 28/38 groups. The centered triple effects
are .0000166051/.0000883102.

| Witness | Observed exact / substitution / indel lift per 1,000 | EDIT coefficients on s, same order | Maximum s |
| --- | --- | --- | ---: |
| ZL EVA | 10.929 / 6.765 / 8.101 | .392263 / .250783 / .169035 | .045137 |
| IT EVA | 5.894 / 7.151 / 9.308 | .449319 / .226835 / .161213 | .033308 |

The activation bounds apply at one seed. More seeds only lower
the maximum s. In ZL, the loose exact interval ends near .0304,
while the loose indel interval starts near .0420. In IT, the indel
lower bound is about .0515. EXACT coefficients for both near
types are negative, while all observed near lifts are positive.

## Verification and scope

Two strict E008 TRAIN passes close. Producer 150.67 s and auditor
158.52 s, each about 100 MiB. Audit agrees exactly, including all
42 physical group deletions. Both archives have SHA256
`ecf5bc45c272ce8d7c5236dc71f6a43fe83ca4cbb072c4f7812b58558293c059`.
The output-only verification recalculates all group targets and
coefficient bounds and checks both input journals. Its first
invocation retained the previous experiment's quanta assertion.
The corrected verification checks the recorded 10^12 units and
passes. It never opens the study input. The earlier invented
qualification had mistaken check labels. Its original artifacts
remain, with an accurate source-free qualification bound at freeze.

The results concern complete conditional word probabilities,
given known roles, target familiarity and other-parity words.
They do not rule out other coupled histories or methods of
assigning related forms to roles. No intermediate breakthrough
or language evidence is claimed.

[Protocol](../experiments/E1991_SHARED_EDIT_SEEDS_PROTOCOL.md) |
Closure
