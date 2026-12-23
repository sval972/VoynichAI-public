_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2406 historical whole-work tournament

**1 of six ten-book marks passed.** The two Naibbe marks test recognition on Dante and Manzoni. Grille and self-citation use two seed batches with nominal work labels. Both masks score the same book. The fixed-reader and original-statistic results are descriptive. The primary threshold uses only the fitted reader and revised novelty gain per observed word. It cannot isolate improvement due to fitting because calibration bands and reference scales also differ.

**Close E2406. Only Naibbe on Dante passed.** It received nine correct all-six and nine correct wrong-omission calls, ten credited refusals and zero false admissions. For this pass, **robustness to removing 19–25 could not be assessed**. The same five-family roster credited a correct present truth in only three of its ten matched wrong-omission offers. On Manzoni, Naibbe received six all-six calls and eight wrong-omission calls. Both works had complete jointly assessable true omissions and complete deletion controls. No grille or self-citation seed batch reached eight all-six calls.

All 174 distinct books were generated. The audit verified 6,080 offers on 112 roster models, 88 of which produced at least one assessable call. Scoring took 144.3125 CPU seconds, and independent replay took 3.796875. All six stochastic marks had ten distinct challenge hashes. The sole pass recognizes an implementation already subject to a finite manuscript exclusion under all its tournament settings. Its historical recognition does not reopen that implementation. Under the prespecified strategy branch the next scientific priority is historical language-transfer calibration; the first eligible registration depends on the separate passage gate. [Finite-support decision](PHASE1_FITTED_SETTINGS_AND_FINITE_SUPPORT.md)

## Joint results

Each count below is out of ten assigned books. Correct requires the same supported unique truth in both full masks and survives any calibrated reduced contradiction. False counts an observed full admission or tie even if the other full mask lacks support. A pass requires ≥8 correct in each present arm, all ten jointly assessable omissions, ≥9 clean refusals, ≤1 false admission, ten distinct book hashes and the deletion check.

| Work / batch | Family | All six correct | Wrong omitted correct | True omitted assessable | Credited refusals | Observed false | Hashes | Deletion veto | Deletion missing | Mark |
|---|---|---|---|---|---|---|---|---|---|---|
| Dante | grille | 4 | 4 | 10 | 10 | 0 | 10 | no | no | no mark |
| Dante | naibbe | 9 | 9 | 10 | 10 | 0 | 10 | no | no | pass |
| Dante | timm | 7 | 7 | 10 | 10 | 0 | 10 | no | no | no mark |
| Manzoni | grille | 7 | 7 | 10 | 10 | 0 | 10 | no | no | no mark |
| Manzoni | naibbe | 6 | 8 | 10 | 10 | 0 | 10 | no | no | no mark |
| Manzoni | timm | 7 | 7 | 10 | 10 | 0 | 10 | no | no | no mark |

- Dante / naibbe credited-slot qualifications: robustness to removing 19–25 could not be assessed.
- Manzoni / naibbe credited-slot qualifications: robustness to removing 19–25 could not be assessed.

Manzoni was generated last. The following counts retain missing books, distinguish the default and alternate halves, and show the maximum support available for the two present offers. Grille's alternate is represented in the fitting grid. Naibbe's combination and the self-citation interpolation are unseen.

| Work / batch | Family | Setting half | All six correct / supported | Wrong omitted correct / supported | True omitted supported / 5 |
|---|---|---|---|---|---|
| Dante | grille | default | 1/5 | 1/5 | 5 |
| Dante | grille | alternative | 3/5 | 3/5 | 5 |
| Dante | naibbe | default | 4/5 | 4/5 | 5 |
| Dante | naibbe | alternative | 5/5 | 5/5 | 5 |
| Dante | timm | default | 4/5 | 4/5 | 5 |
| Dante | timm | alternative | 3/5 | 3/5 | 5 |
| Manzoni | grille | default | 2/5 | 2/5 | 5 |
| Manzoni | grille | alternative | 5/5 | 5/5 | 5 |
| Manzoni | naibbe | default | 4/5 | 5/5 | 5 |
| Manzoni | naibbe | alternative | 2/5 | 3/5 | 5 |
| Manzoni | timm | default | 4/5 | 4/5 | 5 |
| Manzoni | timm | alternative | 3/5 | 3/5 | 5 |

## Descriptive reader and statistic comparisons

Each triplet below counts joint correct full offers, joint correct wrong-family omissions and credited true-omission refusals, each out of ten. Only the fitted/revised column is eligible for a primary mark. Both setting selection and calibration scales differ between readers. The linked evidence retains the actual settings, all 224 raw cells and their paired transitions.

| Work / batch | Family | Original, fixed | Original, fitted | Revised, fixed | Revised, fitted |
|---|---|---|---|---|---|
| Dante | grille | 0 / 0 / 0 | 0 / 0 / 0 | 7 / 7 / 10 | 4 / 4 / 10 |
| Dante | naibbe | 0 / 1 / 0 | 0 / 0 / 0 | 5 / 5 / 10 | 9 / 9 / 10 |
| Dante | timm | 0 / 2 / 0 | 0 / 1 / 0 | 9 / 9 / 10 | 7 / 7 / 10 |
| Manzoni | grille | 0 / 0 / 0 | 0 / 0 / 0 | 7 / 9 / 10 | 7 / 7 / 10 |
| Manzoni | naibbe | 0 / 1 / 0 | 0 / 2 / 0 | 5 / 5 / 10 | 6 / 8 / 10 |
| Manzoni | timm | 0 / 2 / 0 | 0 / 0 / 0 | 10 / 10 / 10 | 7 / 7 / 10 |

## Deterministic outcomes and deletion support

| Work | Family | Book hashes | Distinct observed book/roster outcomes | Counts after collapsing repetitions |
|---|---|---|---|---|
| Dante | abbreviate | 1 | 7 | other supported 6, refused 1 |
| Dante | coordinate | 1 | 7 | other supported 6, refused 1 |
| Dante | plain | 1 | 7 | other supported 6, refused 1 |
| Manzoni | abbreviate | 1 | 7 | other supported 6, refused 1 |
| Manzoni | coordinate | 1 | 7 | other supported 6, refused 1 |
| Manzoni | plain | 1 | 7 | other supported 6, refused 1 |

- Dante: 10 distinct available deletion outputs across the ten assigned draws. Six Vitruvius deletion draws were unused by design.
- Manzoni: 10 distinct available deletion outputs across the ten assigned draws. Six Vitruvius deletion draws were unused by design.

## Other present truths on each true-omission roster

Each row has a true mechanism available among the five candidates. These ten wrong-family omissions per primary mark used exactly the roster that produced the corresponding true-omission calls.

| Work | Family absent | Present truth | Draw (0–9) | IT full | ZL full | Joint support | Credited correct | Admitted in either full mask |
|---|---|---|---|---|---|---|---|---|
| Dante | grille | abbreviate | 1 | refusal | refusal | yes | no | none |
| Dante | grille | abbreviate | 6 | refusal | refusal | yes | no | none |
| Dante | grille | coordinate | 0 | refusal | refusal | yes | no | none |
| Dante | grille | coordinate | 5 | refusal | refusal | yes | no | none |
| Dante | grille | naibbe | 4 | correct | correct | yes | yes | naibbe |
| Dante | grille | naibbe | 9 | correct | correct | yes | yes | naibbe |
| Dante | grille | plain | 3 | refusal | refusal | yes | no | none |
| Dante | grille | plain | 8 | refusal | refusal | yes | no | none |
| Dante | grille | timm | 2 | refusal | correct | yes | no | timm |
| Dante | grille | timm | 7 | refusal | refusal | yes | no | none |
| Dante | naibbe | abbreviate | 2 | refusal | refusal | yes | no | none |
| Dante | naibbe | abbreviate | 7 | refusal | refusal | yes | no | none |
| Dante | naibbe | coordinate | 1 | refusal | refusal | yes | no | none |
| Dante | naibbe | coordinate | 6 | refusal | refusal | yes | no | none |
| Dante | naibbe | grille | 0 | correct | correct | yes | no | grille |
| Dante | naibbe | grille | 5 | correct | correct | yes | yes | grille |
| Dante | naibbe | plain | 4 | refusal | refusal | yes | no | none |
| Dante | naibbe | plain | 9 | refusal | refusal | yes | no | none |
| Dante | naibbe | timm | 3 | correct | correct | yes | yes | timm |
| Dante | naibbe | timm | 8 | correct | correct | yes | yes | timm |
| Dante | timm | abbreviate | 4 | refusal | refusal | yes | no | none |
| Dante | timm | abbreviate | 9 | refusal | refusal | yes | no | none |
| Dante | timm | coordinate | 3 | refusal | refusal | yes | no | none |
| Dante | timm | coordinate | 8 | refusal | refusal | yes | no | none |
| Dante | timm | grille | 2 | refusal | correct | yes | no | grille |
| Dante | timm | grille | 7 | correct | correct | yes | yes | grille |
| Dante | timm | naibbe | 1 | correct | correct | yes | yes | naibbe |
| Dante | timm | naibbe | 6 | correct | correct | yes | yes | naibbe |
| Dante | timm | plain | 0 | refusal | refusal | yes | no | none |
| Dante | timm | plain | 5 | refusal | refusal | yes | no | none |
| Manzoni | grille | abbreviate | 0 | refusal | refusal | yes | no | none |
| Manzoni | grille | abbreviate | 5 | refusal | refusal | yes | no | none |
| Manzoni | grille | coordinate | 4 | refusal | refusal | yes | no | none |
| Manzoni | grille | coordinate | 9 | refusal | refusal | yes | no | none |
| Manzoni | grille | naibbe | 3 | correct | correct | yes | yes | naibbe |
| Manzoni | grille | naibbe | 8 | correct | correct | yes | yes | naibbe |
| Manzoni | grille | plain | 2 | refusal | refusal | yes | no | none |
| Manzoni | grille | plain | 7 | refusal | refusal | yes | no | none |
| Manzoni | grille | timm | 1 | refusal | correct | yes | no | timm |
| Manzoni | grille | timm | 6 | correct | correct | yes | no | timm |
| Manzoni | naibbe | abbreviate | 1 | refusal | refusal | yes | no | none |
| Manzoni | naibbe | abbreviate | 6 | refusal | refusal | yes | no | none |
| Manzoni | naibbe | coordinate | 0 | refusal | refusal | yes | no | none |
| Manzoni | naibbe | coordinate | 5 | refusal | refusal | yes | no | none |
| Manzoni | naibbe | grille | 4 | refusal | correct | yes | no | grille |
| Manzoni | naibbe | grille | 9 | correct | correct | yes | yes | grille |
| Manzoni | naibbe | plain | 3 | refusal | refusal | yes | no | none |
| Manzoni | naibbe | plain | 8 | refusal | refusal | yes | no | none |
| Manzoni | naibbe | timm | 2 | correct | correct | yes | yes | timm |
| Manzoni | naibbe | timm | 7 | correct | correct | yes | yes | timm |
| Manzoni | timm | abbreviate | 3 | refusal | refusal | yes | no | none |
| Manzoni | timm | abbreviate | 8 | refusal | refusal | yes | no | none |
| Manzoni | timm | coordinate | 2 | refusal | refusal | yes | no | none |
| Manzoni | timm | coordinate | 7 | refusal | refusal | yes | no | none |
| Manzoni | timm | grille | 1 | correct | correct | yes | yes | grille |
| Manzoni | timm | grille | 6 | correct | correct | yes | yes | grille |
| Manzoni | timm | naibbe | 0 | correct | correct | yes | yes | naibbe |
| Manzoni | timm | naibbe | 5 | correct | correct | yes | yes | naibbe |
| Manzoni | timm | plain | 4 | refusal | refusal | yes | no | none |
| Manzoni | timm | plain | 9 | refusal | refusal | yes | no | none |

## Deletion-control calls accompanying the four source-free batch marks

Each batch uses the same roster models on all twenty source-based deletion controls. The four columns retain status and all admitted or tied recipients. A missing assessment cannot pass this control.

### Dante / grille

| Deletion work | Draw | IT full | ZL full | IT reduced | ZL reduced | Calibrated reduced admission to batch family | Missing for family |
|---|---|---|---|---|---|---|---|
| Dante | 0 | refusal | refusal | refusal | refusal | no | no |
| Dante | 1 | refusal | refusal | refusal | refusal | no | no |
| Dante | 2 | refusal | refusal | refusal | refusal | no | no |
| Dante | 3 | refusal | refusal | refusal | refusal | no | no |
| Dante | 4 | refusal | refusal | refusal | refusal | no | no |
| Dante | 5 | refusal | refusal | refusal | refusal | no | no |
| Dante | 6 | refusal | refusal | refusal | refusal | no | no |
| Dante | 7 | refusal | refusal | refusal | refusal | no | no |
| Dante | 8 | refusal | refusal | refusal | refusal | no | no |
| Dante | 9 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 0 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 1 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 2 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 3 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 4 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 5 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 6 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 7 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 8 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 9 | refusal | refusal | refusal | refusal | no | no |

### Dante / timm

| Deletion work | Draw | IT full | ZL full | IT reduced | ZL reduced | Calibrated reduced admission to batch family | Missing for family |
|---|---|---|---|---|---|---|---|
| Dante | 0 | refusal | refusal | refusal | refusal | no | no |
| Dante | 1 | refusal | refusal | refusal | refusal | no | no |
| Dante | 2 | refusal | refusal | refusal | refusal | no | no |
| Dante | 3 | refusal | refusal | refusal | refusal | no | no |
| Dante | 4 | refusal | refusal | refusal | refusal | no | no |
| Dante | 5 | refusal | refusal | refusal | refusal | no | no |
| Dante | 6 | refusal | refusal | refusal | refusal | no | no |
| Dante | 7 | refusal | refusal | refusal | refusal | no | no |
| Dante | 8 | refusal | refusal | refusal | refusal | no | no |
| Dante | 9 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 0 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 1 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 2 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 3 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 4 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 5 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 6 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 7 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 8 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 9 | refusal | refusal | refusal | refusal | no | no |

### Manzoni / grille

| Deletion work | Draw | IT full | ZL full | IT reduced | ZL reduced | Calibrated reduced admission to batch family | Missing for family |
|---|---|---|---|---|---|---|---|
| Dante | 0 | refusal | refusal | refusal | refusal | no | no |
| Dante | 1 | refusal | refusal | refusal | refusal | no | no |
| Dante | 2 | refusal | refusal | refusal | refusal | no | no |
| Dante | 3 | refusal | refusal | refusal | refusal | no | no |
| Dante | 4 | refusal | refusal | refusal | refusal | no | no |
| Dante | 5 | refusal | refusal | refusal | refusal | no | no |
| Dante | 6 | refusal | refusal | refusal | refusal | no | no |
| Dante | 7 | refusal | refusal | refusal | refusal | no | no |
| Dante | 8 | refusal | refusal | refusal | refusal | no | no |
| Dante | 9 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 0 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 1 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 2 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 3 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 4 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 5 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 6 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 7 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 8 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 9 | refusal | refusal | refusal | refusal | no | no |

### Manzoni / timm

| Deletion work | Draw | IT full | ZL full | IT reduced | ZL reduced | Calibrated reduced admission to batch family | Missing for family |
|---|---|---|---|---|---|---|---|
| Dante | 0 | refusal | refusal | refusal | refusal | no | no |
| Dante | 1 | refusal | refusal | refusal | refusal | no | no |
| Dante | 2 | refusal | refusal | refusal | refusal | no | no |
| Dante | 3 | refusal | refusal | refusal | refusal | no | no |
| Dante | 4 | refusal | refusal | refusal | refusal | no | no |
| Dante | 5 | refusal | refusal | refusal | refusal | no | no |
| Dante | 6 | refusal | refusal | refusal | refusal | no | no |
| Dante | 7 | refusal | refusal | refusal | refusal | no | no |
| Dante | 8 | refusal | refusal | refusal | refusal | no | no |
| Dante | 9 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 0 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 1 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 2 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 3 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 4 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 5 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 6 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 7 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 8 | refusal | refusal | refusal | refusal | no | no |
| Manzoni | 9 | refusal | refusal | refusal | refusal | no | no |

## Resources and interpretation

The generator sealed 174/174 distinct scheduled books. Audit verified 6,080 offers, 112 roster models, 224 raw cells and 48 combined cells. Support depends on both generated queries and usable reference and calibration books.

| Work / batch | Family | Distinct scheduled books | Books sealed | Distinct output hashes | Distinct source interval sets |
|---|---|---|---|---|---|
| Dante | abbreviate | 1 | 1 | 1 | 1 |
| Dante | coordinate | 1 | 1 | 1 | 1 |
| Dante | delete | 10 | 10 | 10 | 1 |
| Dante | grille | 10 | 10 | 10 | 0 |
| Dante | naibbe | 10 | 10 | 10 | 10 |
| Dante | plain | 1 | 1 | 1 | 1 |
| Dante | timm | 10 | 10 | 10 | 0 |
| Manzoni | abbreviate | 1 | 1 | 1 | 1 |
| Manzoni | coordinate | 1 | 1 | 1 | 1 |
| Manzoni | delete | 10 | 10 | 10 | 1 |
| Manzoni | grille | 10 | 10 | 10 | 0 |
| Manzoni | naibbe | 10 | 10 | 10 | 10 |
| Manzoni | plain | 1 | 1 | 1 | 1 |
| Manzoni | timm | 10 | 10 | 10 | 0 |
| Virgil | abbreviate | 1 | 1 | 1 | 1 |
| Virgil | coordinate | 1 | 1 | 1 | 1 |
| Virgil | grille | 18 | 18 | 18 | 0 |
| Virgil | naibbe | 20 | 20 | 20 | 20 |
| Virgil | plain | 1 | 1 | 1 | 1 |
| Virgil | timm | 20 | 20 | 20 | 0 |
| Vitruvius | abbreviate | 1 | 1 | 1 | 1 |
| Vitruvius | coordinate | 1 | 1 | 1 | 1 |
| Vitruvius | delete | 6 | 6 | 6 | 1 |
| Vitruvius | grille | 6 | 6 | 6 | 0 |
| Vitruvius | naibbe | 6 | 6 | 6 | 6 |
| Vitruvius | plain | 1 | 1 | 1 | 1 |
| Vitruvius | timm | 6 | 6 | 6 | 0 |

| Family | Scheduled | Grants issued | Child exits retained | Monitor faults | Measured whole Python CPU seconds | Retained bytes |
|---|---|---|---|---|---|---|
| abbreviate | 4 | 4 | 4 | none | 127.78 | 775975 |
| coordinate | 4 | 4 | 4 | none | 109.53 | 544430 |
| delete | 26 | 26 | 26 | none | 852.33 | 5508859 |
| grille | 44 | 44 | 44 | none | 1271.58 | 13223993 |
| naibbe | 46 | 46 | 46 | none | 1514.92 | 10127248 |
| plain | 4 | 4 | 4 | none | 128.56 | 767657 |
| timm | 46 | 46 | 46 | none | 1338.44 | 18912487 |

| Pass | CPU seconds | Peak working set, bytes | Peak pagefile, bytes | Final private bytes |
|---|---|---|---|---|
| scored | 144.3125 | 202358784 | 194080768 | 114696192 |
| audited | 3.796875 | 137560064 | 129429504 | 53059584 |


All original and revised statistics, fixed and fitted calls, paired transitions, raw half/setting counts, omissions and calibrated reduced views · Two cross-tables with exact book hashes · Independent audit · [Registered thresholds, historical scope and resource limits](../experiments/E2406_WHOLE_WORK_TOURNAMENT.md)
