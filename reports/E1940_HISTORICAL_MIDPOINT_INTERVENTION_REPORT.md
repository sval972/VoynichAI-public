# E1940 - Historical midpoint totals help without recovering the exact rate

## In plain language

We applied the Voynich-style half-word shuffle to a
known medieval text recorded both with its abbreviations
and with those same abbreviations expanded. We used
paired positions and kept the two spellings separate.
Keeping the midpoint sign totals improved exact
repetition in both forms. Neither form met the
calibration threshold. The difference in how much the
model benefited from abbreviation was about .21 repeats
per thousand opportunities, below the prespecified
half-repeat criterion. This particular known change
does not supply a diagnostic for Voynich abbreviation.

## Frozen evidence

Exact rates per thousand all-width cross-line pairs in
the same recorded page event, with equal event weights.

| Reading and orientation | Observed | Free stocks | Midpoint totals | Gain in absolute error [range] |
|---|---:|---:|---:|---:|
| Abbreviated, heads fixed | 2.416 | .176 | .943 | .763 [.616,.912] |
| Abbreviated, tails fixed | 2.416 | .176 | .947 | .768 [.624,.919] |
| Expanded, heads fixed | 2.583 | .208 | 1.180 | .969 [.771,1.190] |
| Expanded, tails fixed | 2.583 | .208 | 1.185 | .975 [.781,1.202] |

All four exact midpoint-rate residual ranges stay above
the ±1 calibration margin. The mean absolute error
improvement is computed separately at each page before
averaging. Neither form meets the >1 gain conjunction.
The paired abbreviated-minus-expanded change is
−.206 [−.317,−.115] with heads fixed and
−.207 [−.318,−.111] with tails fixed. Both are
smaller than .5 throughout their points, deletions and
ranges. The registered intervention outcome is
HISTORICAL_MIDPOINT_INTERVENTION_OPEN.

The midpoint-totals law meets the ±5 near-repeat
diagnostic in both forms and both directions.
Near rates use different same-width denominators for
the two forms. The historical estimates do not directly
match the Voynich sample's roles or width selection.
There is no prevalence claim about other historical
texts or languages.

## Verification and next step

All 123 original page events contribute. The paired
hash selection retains 7,835 record positions,
including 2,243 with an explicit expansion. Both forms
draw exactly the same positions and all 123 events
have movable label support. The original 59,158 accepted
and 4,068 excluded record counts match E013. The two
archives are byte-identical. Freeze
b71ea0e278b9a29dac408e7b6fa5b756bcc25829.
Production and audit take 8.02 and 11.83 seconds below
256 MiB. Both exact derived historical passes are
closed. No Voynich text, raw edition, images, external
or protected sources and no retry.

The intervention changes the edited historical spelling.
These positions and page events represent a selected
historical witness. The result does not establish a
physical alphabet, language evidence for Voynich or
a certified intermediate breakthrough. Return to the
manuscript on eligible TRAIN and test whether midpoint
discrimination persists across the existing typed and
grouped-unit projections on exactly the same positions.
[Protocol](../experiments/E1940_HISTORICAL_MIDPOINT_INTERVENTION_PROTOCOL.md) |
Closure.
