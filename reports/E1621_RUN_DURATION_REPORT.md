_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1621 — Literal i runs stop too often after two signs for stationary extension

## In plain language

We counted every uninterrupted run of typed `i` and `e` in retained
training words. We asked whether each run could start with its own
chance of adding another sign, then keep that chance until it stops.
The chance can vary arbitrarily across words and pages. Under that
rule, if a proportion x of runs reach two signs, at least x squared
must reach three.

The typed `i` runs miss that minimum by a wide margin. Giving each
physical group equal weight, about 71–74% reach two signs but only
about 3% reach three. The rule requires at least about 51–55% to
reach three. The result holds in both full recordings and on the
shared lines where the entire retained text agrees. The smaller
`e` discrepancy misses the registered margin on the shared lines.
The audit matched every recorded run and exact calculation.

The `i` result distinguishes a fixed continuation rule from a rule
that chooses a run length or changes continuation with the count.
The result applies to typed signs. Several may be grouped into one
written form, or the transcription conventions may change counts.
Next test whether the documented grouped notation preserves the
literal repetitions before using them to constrain a physical model.

## Frozen evidence

`RUN_TYPE_SPECIFIC_DECISIONS`, exact `AUDIT_PASS`, freeze
`7b53c49d5a5f7cf97f66749723c3d9d115fba3cd`. S2 and S3 are
equal-physical-group probabilities of reaching two and three signs.
D is S2 squared minus S3, with descriptive 95% group ranges.

| Sign and cohort | Runs / groups | S2 | S3 | D [range] |
| --- | ---: | ---: | ---: | ---: |
| i, ZL | 912 / 42 | .713729 | .029343 | .480067 [.364906,.595592] |
| i, IT | 2,318 / 45 | .720935 | .034208 | .485540 [.397718,.576455] |
| i, exact shared | 551 / 40 | .744525 | .027039 | .527279 [.404769,.650575] |
| e, ZL | 2,239 / 39 | .243044 | .021475 | .037596 [.017732,.063747] |
| e, IT | 5,397 / 44 | .270331 | .042104 | .030975 [.007652,.054486] |
| e, exact shared | 1,396 / 39 | .233705 | .026681 | .027937 [.010105,.049942] |

The shared `e` point misses the .03 criterion. Its positive range
and both full-view results remain recorded. Pooled `i` discrepancy
is .331011 ZL, .309727 IT and .322828 exact shared. The conservative
distance from a stationary mixture on the three-category empirical
distribution is .1600/.1618/.1758 on equal-group weighting. This is
an exact distribution-level distance bound, not a population estimate
with those lower endpoints. Maximum observed counts are four in IT
and three in ZL and the shared tails. No count was capped.

Unknown boundary or transcription rules, an elapsed-age word limit
and merged graphical units remain compatible with the observations.
The three cohorts share records and all are adaptive TRAIN. This
quantifies a reproducible conditional mechanism constraint. No
historical unit, language, meaning or certified intermediate breakthrough.

Complete producer and auditor outputs are byte-identical, SHA256
`e42591463458f788a25b1064fe71fb819fe2726fc41209a6b09a33386d9d8d9c`.
Producer 1.89 s, auditor 2.76 s, under 96 MB. Two exact TRAIN passes
consumed and closed. No raw, images, protected text, outside source,
