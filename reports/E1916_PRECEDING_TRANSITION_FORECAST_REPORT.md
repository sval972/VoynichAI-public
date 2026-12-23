# E1916 - Lower-order information transfers across adjacent lines

## In plain language

The previous experiment kept the Voynich line's short sign
counts fixed when shuffling it. Here we asked whether those
patterns can be forecast before seeing the next line's
signs. We supplied only its total sign count and, to two
models, the unspaced text of the immediately preceding
line. Both models forecast the whole next sequence better
than a model using distant training pages alone. The gain
was almost the same when the preceding line supplied
two-sign counts and the amount of evidence per context
as when it supplied exact three-sign counts. This leaves
open whether the past line is useful because it is nearby
or because it shares the page's style with the next line.
A comparison of immediate and older same-page lines can
test that distinction.

## Evidence

ZL and IT were fitted and scored separately. The
conservative consecutive strict-line template from E1108
supplied 226 links in 35 ZL groups and 1,213 links in
43 IT groups. Predecessor redistribution changed the
update for 226 and 1,210 links, respectively. It moved
27.82% and 29.37% of predecessor event mass on average.
The first sign pair and every later sign are charged.
Target length is supplied and there is no target
adaptation, cut placement or actual word count.

Held score differences below are bits saved per target
sign, with physical groups weighted equally. Group
intervals use 2,000 seeded resamples.

| Comparison | ZL mean [interval] | IT mean [interval] |
|---|---:|---:|
| MATCHED minus BASE | +.02622 [.01744,.03793] | +.02581 [.01961,.03216] |
| LOCAL minus BASE | +.02990 [.01936,.04274] | +.02656 [.02031,.03294] |
| LOCAL minus MATCHED | +.00367 [−.00116,.00853] | +.00075 [−.00152,.00300] |

Both updates beat the static BASE by the .01-bit rule.
The exact three-sign update and the matched control
meet equivalence under the same practical margin in
both witnesses. Their deletion ranges are [.00238,.00465]
and [.00035,.00128]. The control is itself a full
three-sign conditional predictor whose fitted BASE law
remains unchanged. Only the *additional* predecessor
information is projected to the lower-order margins.

The resulting classification is
PRECEDING_TRANSITION_FORECAST_LOWER_ORDER_GAIN.
This is conditional predictive evidence for local shared
composition at the information scale available in
MATCHED. The experiment compares the two prior-20 update
laws and one static model on reused TRAIN material.
It supplies recorded adjacency, strict-line selection and
true target length. It leaves chronology, site of physical
division, mechanisms of style and meaning unsettled.
The result is not a certified intermediate breakthrough.

## Verification and next test

The direct producer scored individual target signs. The
independent auditor scored exact rational probabilities
by event multiplicity. Maximum difference 8.88e−16.
Link identities and group counts agree with E1914. The
two passes took 2.61 and 4.36 seconds and peaked at
about 103 and 104 MiB. Freeze
c248c6931860173bfa9b3173b09a89e6b5febc86.
All six exact passes closed, including the two derived
E008 text passes and four E1108 link metadata passes.
No raw or protected data, images, new retrieval or
external code.

The verified link geometry has 75 consecutive three-line
chains in 25 ZL groups and 903 in 42 IT groups. Test the
immediate line against the line two positions back on
that same target roster, with the update evidence per
two-sign context matched across both donors. Check
whether either donor still beats a common static baseline.
This sample is smaller in ZL, and insufficient precision
would leave the positional comparison open.
