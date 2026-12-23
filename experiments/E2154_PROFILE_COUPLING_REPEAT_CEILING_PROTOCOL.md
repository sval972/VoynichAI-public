# E2154. Exact-repeat ceiling for two fitted latent spelling profiles

## Question and sources

E2153's complete word marginal misses same-role repeats.
Evaluate a rival in which neighboring words can share
the two existing spelling profiles as strongly as any
stationary pair of profile states allows. The comparison
holds E2153's complete per-word marginal throughout.
This tests a bounded profile-only explanation and leaves
direct word reuse as a distinct candidate.

Use exact E008 derived strict TRAIN,
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`,
and exact derived E1142 TRAIN annotations,
`results/E1142/v1/metadata_frame.json`, SHA256
`ffda77b23b38d7e12283004325f73e49f9bec8b07fb2493285919c8a215ad0a0`.
One producer and one auditor pass per file. Preserve
the original five physical-group folds, separate
recorded witnesses, exact E1723 annotation joins,
5,000/12,676 noninitial words and current roles.
Both A and B require 50 words and four groups per
role and fold of fitting. Retain support if this
gate fails, with no fit. Only fitting labels influence
the models. Target annotations never enter a forecast.

Literal history checks for E008
and E1142
accompany the authored scope review of E1142/E1143,
E1723, E1963/E1969, E1978, E2096, E2101/E2103 and
E2153. Earlier exact passes stay closed. Both files
have established prior exposure. No old result
payload, protected material, raw corpus, images,
historical data or outside source enters this trial.

## Reconstruct the fixed word marginal

Rebuild only the exact E2153 persistent law.
Use its recorded grouped-path inventory, pooled
start and stop, A/B profile estimates, common
positive prior, group-balanced cohort weights
and complete path sum. For a word w, retain
the separate joint probabilities M_h(w) for
the two states h. For each typed width, compute
each state's full width mass and fitting-stock
mass by independent dynamic sums. The remainder
supplies the unfamiliar category. Honor exact
empty and full category support.

Apply the exact same per-stratum calibration used
in E2153 to both state contributions. The common
factor depends on width and fitting familiarity
and makes the pooled complete word probability
equal to E2153's Q(w). No width or familiarity is
given to the predictor. Integrate the calibrated
contributions over widths 1 through 48 and
both membership categories. The calibrated width
table retains a small tail beyond width 48. Keep
that mass as one explicit overflow event while
preserving every scored E2153 word probability.
For the primary ceiling, allow any division of
this overflow mass between the two states.
For complete-score, minimum-repeat and substitution
diagnostics, allocate it in proportion to the
in-cap state masses. This yields normalized state
probabilities pi and state-conditional word laws
Q_h for those diagnostics. Check all mass identities and
replay E2153's 4,741/12,388 lag-one independent
repeat slots and report-level rate residuals.

## Pair family and exact bound

The two same-role states have the same marginal pi.
Every joint distribution of them has diagonal
pi_A−t, pi_B−t and both off-diagonals t, with
0 <= t <= min(pi_A,pi_B). Spellings are drawn
independently from their state laws conditional
on the pair of states. The coupling may vary
with layout or lag, fixed before spelling the pair.

For a known earlier spelling u, the later repeat
probability is maximal at t=0 for any fixed pi.
Relative to complete
state sharing, moving mass t off the diagonal
subtracts t times (Q_A(u)−Q_B(u)) squared divided
by Q(u). This holds for every anchor spelling.
At t=0, the conditional repeat is a sum of
nonnegative constants divided by pi_A and pi_B.
It is convex as overflow moves between the states.
Take the larger of the two extreme overflow
allocations for each anchor. Positive empirical
excess above that sharing ceiling
therefore rejects the entire stated coupling family
for these fixed word laws. The independent endpoint
has t=pi_A*pi_B. The opposite endpoint supplies
the minimum repeat forecast.

Keep whole-word forecast scores for SHARED and
INDEPENDENT on the same targets at the latest
same-role anchor, with no held-word membership,
width or class oracle. For a fitting-known anchor
with a nonempty one-codepoint substitution set
in the fit stock, keep the E2096 exact typed width
and q/y restrictions. This event's conditional
probability is affine in t, so the larger endpoint
is a conservative anchorwise ceiling. Those
maxima need not coexist with the exact-repeat
maxima in any one model. It is a separate diagnostic.

## Assessment and stopping

Primary L1 includes every strict same-page and
same-role target with a previous such word.
Preserve the matched longer-history companions
L1_ON_L3 and L3 for targets with three such
previous words. Never cross literal pages or
replace missing past anchors. Use the unchanging
observed target and its real earlier spelling.
L1 requires 1,000 trials in 20 physical groups,
lag companions and substitution 500 in 20.
Assess shared-minus-independent whole-word
log score at the same latest targets, with full
1,000/20 and unfamiliar 150/15 gates.

Use equal-physical-group rates, 2,000 paired
resamples, all deletions and practical .005
for rate residuals or .02 bits for score.
Use seeds 2154000 plus 1,000 per view, 100 per
lag order L1, L1_ON_L3, L3, and metric order
upper, independent, lower. Variant metrics upper
and independent use 2154400 plus the view offset.
Latest relative scores use 2154500 plus the view
offset and full/unfamiliar indices 0/1. No companion
rescues the primary. Both L1 upper residuals
positive yields PROFILE_CEILING_EXCEEDED. Both
equivalent or negative yields NO_REGISTERED_UPPER_EXCESS.
A missing gate gives UNASSESSABLE, else OPEN_OR_MIXED.
An upper residual below the ceiling does not
establish joint adequacy or a historical copying rule.

Use independent direct/backward arithmetic for the
complete probability plus exact finite tests of
normalization, all couplings, repeated states,
substitution bounds and planted counterexamples.
The first invented run incorrectly expected the
width-48 table to sum to one. Preserve the failure
and qualify the explicit overflow treatment before
native access, without changing scored word masses,
source, practical margins or repeat endpoints.
Both full owned phases and 84 targeted regressions
must pass. Local CPU with 240 seconds and 768 MiB
per phase, max 8 MiB encoded results and 1 MiB
progress, checkpoints per fit and physical group.
Preserve failures and close both precise scopes.
Retire unopened native phases after an actual
failure, with no rerun or backfill.
