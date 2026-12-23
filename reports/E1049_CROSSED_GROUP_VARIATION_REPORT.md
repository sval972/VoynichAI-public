# E1049 — Exact crossed variation of recorded group counts

## Plain-language explanation

**Question.** In this complete supplied TRAIN collection, how much squared count
variation is associated with character labels, writer labels, their combination
and repetition? This is a follow-up chosen after E1048, not a blind confirmation.

**Approach.** Use only saved count/identity metadata, with all cells and repetitions.
Compare integer-total formulas with direct rational means and deviations. Preserve
every factor/cell/record contribution and check their exact sum against total
variation. A parent audit verifies source identity and every contribution. Constant
counts have zero total variation and undefined shares. No threshold or subset fit.

**Findings.** Exact rational outcomes follow. Primary compares character with
writer squared variation; secondary compares interaction with repetition. These
are descriptive comparisons on supplied labels. The repetition value92 was already
deducible from E1048's signed-difference histogram and is a consistency check,
not a new discovery or prediction. All four parts must add exactly to the total.

**Limitations.** Variation shares are not causal contributions, population variance
components, independent-sample tests, prediction scores or unseen evaluation.
The comparison uses one reused provider collection with unauthenticated identity
labels; site is nested within writer labels. Independent code cannot certify
physical contact, true writers/glyph identities or a manuscript correspondence.
No coordinate-bearing original container, image, protected body or new classifier
was read/computed. E1045retired, E1046oracle-only, E1047unread and E1048unchanged.
No script/language/key/meaning/translation/decipherment follows.

**Next step.** Carry this evidence into the requirements for any observation-unit
comparison: retain writer-conditioned variation and repetition uncertainty rather
than assume one deterministic count per sign. A native or physical claim needs
separately grounded observations and a registered scope. No classifier rescue,
stable-subset selection, holdout opening or automatic source admission.

## Complete authored aggregate

Rational quantities are [numerator,denominator]. Scaled sums share the displayed
common denominator. Shares, when defined, use total squared deviation as divisor.

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "EXACT_CROSSED_GROUP_VARIATION_ONLY",
  "prediction_pass": true,
  "secondary_prediction_pass": true,
  "projection": {
    "records": 7760,
    "writers": 40,
    "labels": 97,
    "recorded_groups": 12382,
    "logical_terms": 19537,
    "common_denominator": 7760,
    "scaled_sums_of_squares": {
      "writer": 272476,
      "character": 22936434,
      "interaction": 5511246,
      "repetition": 713920,
      "total": 29434076
    },
    "sums_of_squares": {
      "writer": [
        68119,
        1940
      ],
      "character": [
        11468217,
        3880
      ],
      "interaction": [
        2755623,
        3880
      ],
      "repetition": [
        92,
        1
      ],
      "total": [
        7358519,
        1940
      ]
    },
    "shares_of_total": {
      "writer": [
        68119,
        7358519
      ],
      "character": [
        11468217,
        14717038
      ],
      "interaction": [
        2755623,
        14717038
      ],
      "repetition": [
        178480,
        7358519
      ]
    },
    "primary": true,
    "secondary": true,
    "adaptive_descriptive_not_causal_or_predictive": true,
    "physical_or_native_reference_admission": false
  },
  "complete_ledgers_identical": true,
  "inputs_identity_after": true,
  "physical_or_native_reference_admission": false
}
```

Raw/checksums/uncertainty/separate witnesses/frozen protocols/results/splits/exposures/27originalpartials/LFS/map and closed scopes preserved. All owned children ended/no pending reading; artifacts local. No push/publish/contact/cloud/provision/reset.
