# E1054 — Independent draws can have dependent pooled adjacency

## Plain-language explanation

**Question.** Does a generator's promise to draw words independently, by itself,
guarantee that all pooled neighboring-word probability tables are independent?

**Approach.** Use no manuscript or source text. Specify 19,525 small binary laws:
each word is drawn separately with a known probability, but that probability may
vary with position. One program averages adjacent probability tables; a second
enumerates every complete sequence and its probability. Compare every exact row.

**Findings.** Primary forecast True; constant-law forecast
True. The nondegenerate alternating law has exact
delta [-1, 16] and total variation [1, 8].
Every complete sequence has positive probability in that example, so deterministic
outputs are not needed. All 19525 profiles agree: 1135 have
zero pooled dependence, 5380 positive covariance and
13010 negative covariance. All 25 constant
profiles are independent after pooling. These are exact constructed population
properties, not measurements of Voynich or simulated sample estimates.

**Limitations.** This does not establish changing probabilities in the manuscript
or the source generator. It does not complete E846's missing law, invalidate
E011's particular predictive result, repair E007/H008's unsupported design, or
change the closed E027/E108 output comparisons. Computationally independent code
shares Python, integer arithmetic, serialization and one protocol; no independent
documentary or physical evidence is supplied. No statistical significance or
finite-sample calibration is claimed. No language, key, meaning or decipherment.

**Next step.** Before any future empirical independence test, specify the full
law or justified restrictions, the exact conditioning/position scheme and the
independently assessable prediction. Do not silently replace independence with
identically distributed draws. No native experiment or larger source/model grid
is authorized by this result. All protected holdouts remain closed.

## Exact analytic and computational scope

The analytic derivation in reports/E1054_SOURCE_FREE_PROBABILITY_ARGUMENT.md
shows delta equals the covariance of adjacent deterministic probability profiles,
TV=2|delta|, and the general centered mixture matrix has rank at most K-1 for K
positive-weight strata. The unrestricted position-specific product family can
fit any observed finite string with point masses; such retrospective saturation
is not prediction or evidence of a historical mechanism.

All probability tables, marginals, signs, ordering and exact rational values are
preserved in both complete gzip ledgers with compressed/decoded checksums. Parent
checks normalization, every profile and binary algebra. Owned qualification
includes complete small-family comparison, explicit hand tables, malformed laws,
both-position failed/missing/mutated actors, deadline refusal and consistently
forged ledger rejection. Original runtime/config/code were frozen and locally
committed before the actual run. The once-only small summary was received whole
and its exact original return is retained. No empirical source input or network.

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "CONSTRUCTED_POPULATION_LAWS_ONLY",
  "primary": true,
  "secondary": true,
  "counts": {
    "profiles": 19525,
    "zero_delta": 1135,
    "positive_delta": 5380,
    "negative_delta": 13010,
    "constant_profiles": 25,
    "constant_independent": 25,
    "strictly_nondegenerate_profiles": 1089
  },
  "min_delta": [
    -1,
    4
  ],
  "max_delta": [
    4,
    25
  ],
  "primary_delta": [
    -1,
    16
  ],
  "primary_TV": [
    1,
    8
  ],
  "complete_ledgers_identical": true,
  "source_inputs": 0,
  "native_inputs": 0
}
```

Raw/checksums/uncertainty/separate witnesses/frozen protocols/results/splits/exposures/28originalpartials/LFS/map and all no-body/unsupported/unread/refused/closed scopes preserved. E1053 original delivery partial and normal missing paths remain. No cloud/push/publication/contact/reset.
