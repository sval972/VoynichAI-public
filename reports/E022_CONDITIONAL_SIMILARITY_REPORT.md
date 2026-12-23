_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E022: neighboring similarity depends on the conditioning scope

Completed numerical run 2026-09-19; independent verification recorded in the linked validation. [Frozen protocol](../experiments/E022_similarity_protocol_v1.md), [canonical v2 results](../results/E022/v2/results.json), [verification](../results/E022/v2/validation.json), [storage-recovery note](../experiments/E022_storage_recovery_v2.md).

## Plain-language explanation

We asked whether nearby manuscript words are unusually similar even after holding their beginnings, endings and lengths fixed. We exchanged complete words only with alternatives that fit those same features and the same first/interior/last position role. The page's vocabulary, every word's spelling and every neighboring ending/beginning pair stayed unchanged.

The answer depends on where an exchange is allowed. Exchanging within a physical folio leaves a small excess of similar neighbors in the original. Restricting exchanges to the same source line removes that positive excess: every tested view has a small negative difference instead. Exact repetitions and words differing by one edit behave differently, so they must not be lumped together as evidence of a copy-and-modify process.

The stricter exchange can change far fewer pairs. Passing a minimum support count does not make a negative result conclusive. This study gives no robust positive neighboring-similarity result across both reference scopes, but it also does not prove that copying is absent or that token edges explain everything.

Artificial independent and copying examples passed the predeclared controls. The real run needed a fresh version after a local file-write error; every completed earlier configuration was preserved for comparison. No new predictor was fitted, no reserved pages were analyzed, and no meanings were recovered.

## Fixed reference and endpoints

Six established training views, each in EVA and exact canonical STA, give twelve saved configurations. The three IT spacing policies are identical, including references and outcomes; tables display IT once. They are not independent replications. ZL strict has 43 scored physical folios, the other displayed views 45. All adjacent pairs remain inside their original source locus.

References reassign donor occurrences within exact `(scope, position role, unit length, first unit, last unit)` cells. FOLIO uses physical folio groups; LOCUS additionally fixes source locus. Mutable cells contain at least two distinct complete forms; identical donor occurrences remain separately sampled without replacement. Each configuration/scope uses 199 fixed-seed permutations. This is an explicit conditional exchangeability model, not a generative reconstruction of manuscript production.

The primary endpoint is the fraction of adjacent pairs at Levenshtein distance at most one in the declared units. It decomposes exactly into equality (distance zero) and one-edit-only (distance one). STA codes count as atomic units, not as their two printed code characters. The primary rate gives each scored folio equal weight, including immutable folios; pair-weighted outcomes and all per-folio counts remain saved.

## All displayed outcomes

Values below are observed minus mean reference rates, in **percentage points**, not percent relative change. Positive means more similarity in the original than under that particular reference.

| View / units | Folio near | Folio equal | Folio edit-1 | Locus near | Locus equal | Locus edit-1 |
|---|---:|---:|---:|---:|---:|---:|
| IT / strict-v1 / EVA | +0.3796 | +0.0611 | +0.3185 | -0.0396 | +0.0311 | -0.0707 |
| IT / strict-v1 / STA | +0.1882 | +0.0530 | +0.1352 | -0.1859 | +0.0114 | -0.1973 |
| ZL / strict-v1 / EVA | +0.2293 | +0.0116 | +0.2178 | -0.1058 | +0.0388 | -0.1446 |
| ZL / strict-v1 / STA | +0.1744 | +0.0412 | +0.1332 | -0.1936 | +0.0436 | -0.2371 |
| ZL / uncertain-join-v1 / EVA | +0.2884 | +0.0534 | +0.2350 | -0.0586 | +0.0193 | -0.0779 |
| ZL / uncertain-join-v1 / STA | +0.1699 | +0.0927 | +0.0772 | -0.1972 | +0.0295 | -0.2267 |
| ZL / uncertain-split-v1 / EVA | +0.3144 | +0.1174 | +0.1969 | -0.0501 | +0.0351 | -0.0852 |
| ZL / uncertain-split-v1 / STA | +0.2358 | +0.1252 | +0.1106 | -0.1807 | +0.0329 | -0.2137 |

Every FOLIO primary mean is positive (+0.1699 to +0.3796 percentage points). Every LOCUS primary mean is negative (-0.1972 to -0.0396). Equality residuals remain small and positive in both scopes; one-edit-only residuals are positive in FOLIO and negative in LOCUS. These signs are descriptive development findings, not twelve independent discoveries.

For example, IT EVA's equal-folio near rate is 5.1189% observed, 4.7393% under FOLIO and 5.1585% under LOCUS. Keeping the line's vocabulary therefore changes the reference answer even though every endpoint pair was already preserved in both scopes. This is consistent with line-level composition contributing to the broader comparison; it is not a causal estimate of a line-composition effect.


Lines show observed minus the full 199-reference range, not confidence intervals. All LOCUS ranges include zero, as do several FOLIO ranges. One-sided upper-rank diagnostics for near range from 0.005 to 0.19 in FOLIO and 0.63 to 0.93 in LOCUS. No corrected significance, population p-value or copying inference is claimed. Folio signs are mixed, and the saved Monte Carlo SE is uncertainty in the simulated reference mean, not uncertainty across independent manuscripts.

## Support: passing gates still permits severe immobility

All 24 configuration/scope gates pass: at least 500 identity-affected pairs and ten folios each with at least 20 such pairs. An identity-affected pair has at least one token position whose complete form can change. This does **not** mean its near/equal/edit-1 category can change.

| View / units | Pairs | Folio affected | Locus affected | Folio groups >=20 | Locus groups >=20 |
|---|---:|---:|---:|---:|---:|
| IT / strict-v1 / EVA | 12676 | 9917 | 1346 | 33 | 16 |
| IT / strict-v1 / STA | 12676 | 9817 | 1820 | 33 | 17 |
| ZL / strict-v1 / EVA | 5000 | 3572 | 578 | 21 | 11 |
| ZL / strict-v1 / STA | 5000 | 3586 | 689 | 22 | 11 |
| ZL / uncertain-join-v1 / EVA | 9026 | 6938 | 966 | 29 | 14 |
| ZL / uncertain-join-v1 / STA | 9026 | 6861 | 1259 | 30 | 13 |
| ZL / uncertain-split-v1 / EVA | 9828 | 7317 | 1019 | 30 | 14 |
| ZL / uncertain-split-v1 / STA | 9828 | 7260 | 1375 | 30 | 13 |

FOLIO can affect token identity in 71.44-78.23% of pairs; LOCUS only 10.37-14.36%. Actual endpoint variability may be smaller. Thus the LOCUS result must not be described as proof of no local dependence, sufficient conditioning or absence of copying. The role constraint also keeps line-first and line-last tokens fixed under LOCUS. Every original locus, inventory, support count and exclusion decision is retained.

## Synthetic calibration

Sixteen independent and sixteen copying datasets each contain eight groups of eight eight-token lines. All artificial forms have identical ends and lengths, so the test must operate on their interiors. Copying uses a fixed 0.5 probability of repeating the previous form, resetting at each line. This deliberately simple positive control is not a fitted historical model.

Equal-group mean near residuals in independent controls are +0.000959 (FOLIO) and +0.004792 (LOCUS); copying controls give +0.182010 and +0.104956. Corresponding copying equality residuals are +0.413235 and +0.234428. These are fractions, not the percentage-point units in the main table. All frozen calibration thresholds and nonzero-variance checks pass before native scoring. Detection of these strong artificial repeats does not establish power for weaker, differently expressed or historically plausible mechanisms.

## Failure preservation and verification

The first run stopped while writing compressed donor data during ZL uncertain-join EVA, after eight native configurations and all synthetic controls completed. Windows reported `OSError: [Errno 22] Invalid argument`; the system cause remains unresolved. All 592 partial files and exact original scripts were hashed and preserved in the failure manifest. The [v2 recovery](../experiments/E022_storage_recovery_v2.md) changes storage only: build donor bytes in memory and write each compressed file once. No protocol, seed, threshold or source changed. Canonical v2 took 124.95 seconds elapsed. Both runs plus reports occupy about 78 MB at this checkpoint.

Independent verification reconstructs source policies from training loci, uses independent STA span packing, reconstructs strata and support, regenerates every donor permutation, and scores every pair using full Levenshtein dynamic programming. It checks position-level endpoint/length/role and group restrictions, exact boundary-pair preservation, all group counts/rates and summaries, synthetic gates and identical IT policies. Complete v1 configuration summaries and uncompressed donor streams are required to agree with v2. All 188 scientific tests pass. See the linked validation for exact replay counts and timing; independent implementation is not independent scholarly judgment.

## Research decision

E022 does not provide a reference-robust excess that would justify promoting a local copy-and-modify mechanism. Keep the compact E011/E017 predictors unchanged. No threshold relaxation, new reference scope or main-holdout evaluation follows this result.

The next bounded step is to resolve the uncertainty explicitly exposed by this study: **how many pairs can actually change the measured edit category, and what is the exact expected rate under these same references?** The [E023 brief](../experiments/E023_design_brief.md) proposes exact finite-population expectations and category support using the already frozen cells, without additional shuffles or new conditioning choices. This can distinguish a well-measured small residual from an uninformative, mostly fixed comparison. It cannot identify historical causation or meaning.

Independent replay verified 17,512 references, 21,855,175 saved donor indices and 54,963,800 reference pair scores, including all eight complete pre-failure configurations.
