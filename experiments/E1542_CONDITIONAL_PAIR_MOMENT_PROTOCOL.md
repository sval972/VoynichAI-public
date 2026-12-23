_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1542 — a necessary pair-moment condition for arbitrary spelling profiles

6November2026,cycle95block3. New TRAIN study; source identities below. No
E1540 repair, E1510 adjacency/gate reopening or strength/smoothing menu.

## Bounded decision and priors

Reject further fitted start/coupling choices: E1501 already tests a special
tail-start law without joint success and parks those menus. E1541 removes
exogenous positive strength schedules as an escape at the SAME fixed marginals,
but cannot control arbitrary profiles or initial laws. Reject another literal
repeat-distance/order contrast: E1208/1209, E1340 and E1510 govern those limits.
Select a different necessary condition, allowing arbitrary latent spelling
profiles rather than the two fitted productive profiles. The question concerns
interior spellings of same-length/same-endpoint words, not repeat adjacency,
grammar MantleCore cuts or within-word reuse. E188, E1373, E1487 and E1503 are
distinct precursors, not duplicated positive findings. Authored-report search
found no earlier pair-PSD test; bounded unmatched searches do not prove novelty.

## Explicit competing mechanisms and proof

PROFILE_PRODUCT: condition on all line counts, all individual word lengths,
all first/last literal signs, both scored endpoint words, and arbitrary latent
profiles. Interior word identities in a cell c=(length,firstsign,lastsign) are
independent draws from the SAME arbitrary distribution B_(line,c). Profiles,
lengths and endpoint layouts may vary arbitrarily and correlate across lines,
pages and groups. They may include arbitrary boundary syntax and glyph-budget
selection depending only on those givens. Conditional on all profiles/givens,
spelling draws across physical groups are independent, so a feature learned
from separate groups does not use the scoring spellings. Within-cell body
position-specific identity laws, identity-conditioned stopping/selection and
finite-inventory allocation remain outside this family.

For ANY fixed real feature f_c(w), and two distinct body positions in cell c,
E[f_c(W_i)f_c(W_j)|profiles,givens]=[E_(B_line,c)f_c(W)]^2>=0.
Any nonnegative weighting and arbitrary profile mixture retains that inequality.
Thus any persistent negative held-design-out pair moment constrains this entire
conditional-product family, not merely one fitted spelling model.

INVENTORY_ALLOCATION provides different predictions: two equal-length/equal-
endpoint spellings with f=-1,+1 drawn once each without replacement give pair
moment-1, while a shared independent mixture has a nonnegative moment. This is
a control and possible rival, not acceptance of E1533's failed depletion law.
Negative association could also reflect position laws, linguistic constraints
or transcription; it would not identify copying, grammar, meaning or cause.

## Frozen feature and separation

Use original E005 TRAIN folds: fold0 is DESIGN, folds1..4 SCORE. These are
adaptive TRAIN roles, never pristine validation. No alternative split is tried.
Actual manuscript word1 remains omitted as in E1165. Among each retained tail,
only body positions1..N-2 participate; first/last scored words stay recorded and
unused in pair sums. All2257lines/17676tailwords/43+45groups remain in ledgers.

For a word of length>=3, phi(w) is its25-dimensional literal interior-character
frequency vector. For length<=2 phi=0. DESIGN pooled body occurrences provide
an exact rational mean mu_c per length/first/last cell; unseen cells use the
uniform25-vector (zero for length<=2). No query occurrence updates a mean.
Let x=phi-mu_c. Aggregate the symmetric pair matrix (x_i*x_j^T+x_j*x_i^T)/2
over ALL same-cell unordered body pairs, divide each DESIGN physical group's
matrix by its ORIGINAL full-tail unordered-pair count, then average groups.
Choose its lowest symmetric eigenvector, sign by its largest absolute coordinate
(first index breaks ties), normalize maximum absolute value to1, round each
coefficient to nearest integer/1024 (ties-to-even). Store resulting integer
weights. f_c(w)=sum_k weight_k*x_k/2048; therefore |f|<=1. No other direction,
feature set, word subset or learning recipe is selected after scoring.
Require lowest/second eigenvalue gap>1e-9 before SCORE arithmetic; otherwise
UNASSESSABLE_DIRECTION, not a different eigenvector or feature recipe.

## Support, primary measurement and frozen interpretation

Before fitting either witness, each needs >=50 same-cell body pairs with
different phi across>=5 DESIGN groups, and>=100 such pairs across>=20 SCORE
groups. These are pre-feature opportunity counts, not sign/effect selection.
If either fails, UNASSESSABLE_SUPPORT; no direction, scores or bootstrap.
Zero/identical-feature/short/unsupported lines and all full-tail denominators
remain. This all-pair moment gate is distinct from E1510's adjacency mobility
gate and authorizes no weaker rerun of that experiment.

If supported, compute pair products and group sums using exact fractions and
divide by each SCORE group's ORIGINAL full-tail unordered-pair count, times1000.
All SCORE groups including zeros receive equal weight. Primary
NEGATIVE_CONDITIONAL_PAIR_MOMENT requires BOTH mean<-0.5 AND upper descriptive
95%group-resampling endpoint<0, in BOTH witnesses. Otherwise UNRESOLVED, never
product-family acceptance/equivalence.2000fixed-feature group draws, PCG64seeds
1542000/1552000, exact sums/linear quantiles. These are expected-moment adequacy
and group sensitivity checks, not a calibrated stochastic rejection probability.

## Sources, qualification and execution

Four NEW derived TRAIN passes only: producer and auditor each read original
E1165/v1/ZL_EVA and IT_EVA/frame.json.gz once; SHAs
5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c and
420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b.
History lookups E1542_ZL/IT_source_history.json UNKNOWN; manual authored lineage
E1165/E1510/E1538/E1539 confirms extensive reuse, not first-use/independence.
No model/archive, query annotations, raw, protected, image or external input.
Same existing split/fold metadata. Verify roles, identities, conservation and
body-cell/features independently. Original witnesses never merged.

Commit code before owned controls. Exhaustive finite mixtures show square
identity/nonnegativity; without-replacement counterexample; independent explicit
pairs vs aggregate moment matrices; exact means/features/score products;
design/scoring isolation, endpoint exclusion, matrix symmetry/eigen rounding,
short/unseen/zero cases, original denominators, support and protected-role
refusal. Full-size2257invented-line dry pipeline before native freeze, <=90s/
256MiB/phase and outputs<=16MiB. At mosttwo preparation-onlyblocks; on failure
park with originals, no retry, gate/eigen-gap/direction/cap/source rescue.

Native hard120s/512MiB perphase,4MiB decoded/frame,16MiBresult,8MiBprogress.
Exact GitHEAD/committed protocol+code+qualification+registration before any
source pass. Producer explicit pair matrices, auditor aggregate sum-outer minus
outer-sum identity; SCORE contractions separately exact. Compare discrete IDs,
means/quantized weights/fraction scores/resample indices exactly; design numeric
matrices/eigen certificates<=1e-10. Categorical outcome must agree. All unused
passes retired on error. No commit between phases. After report/closure/state/
session/localcommit, continue the authorized research loop.
