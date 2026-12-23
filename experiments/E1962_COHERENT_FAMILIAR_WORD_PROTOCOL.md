# E1962 - Coherent complete-word prediction from separate page lines

## Question

E1955 predicts the missing half of a familiar word using other lines
of the same page, but the independent repeat rate remains too low. The
fit and memory mixtures for the two visible halves differ. They need
not describe a common distribution over complete words. Can one
normalized complete-word law preserve the predictive gains in both
directions, predict both halves together, and account for exact
recurrence? This distinguishes the adequacy of independent local
word draws from residual recurrence after such a common word law.
A factorized spelling alternative tests how much the joining odds add
on the same candidate inventory and with the same donor mass.

## Scope and exclusions

The only payload is the established E008 strict typed TRAIN archive,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
The literal lookup returned UNKNOWN_IN_INDEX_COVERAGE. Reconcile E008,
E1938, E1955, E1959 and E1961. This is a different comparison with
one producer and one auditor pass. Older exact scopes stay closed.
Witnesses ZL and IT stay separate with the inherited typed selection
and original word/line positions. No compiled grammar, E013, reused
VAL, FINAL, provider TEST, raw sources, images or external retrieval.

## Fitting and donor information

Use E1955's whole-line scope. Split literal pages by original line
ordinal parity and require two eligible lines on each side. Each side
is held out once. Fit across other physical folds. The actual target
width, original indexed role and off-fold familiar status are supplied.
Predict every familiar complete word on its real slot. Other-fold
familiar means an exact formerly observed complete word in that
witness; support within a width includes all three indexed roles.
No target first or last half is supplied to the complete-word score.
Each audit records excluded pages, both original parity sizes and
exact familiar identities.

For each width and role let broad counts be the fitting counts in the
cell, falling back to all roles at that width for empty cells. Give
each compatible known word baseline weight equal to the product of
the two half counts plus one per half. The normalized law remains on
the known complete-word inventory. JOIN multiplies this product by
(1+c_{uv}/(20 p_u p_v)), where u and v are the two boundary signs
and the two marginal fitting sign distributions have one total uniform
pseudocount per side. This is a fixed-strength joint sign multiplier.
Fit all complete weights once per fold. There is no selected grammar.

For each target cell count the m compatible familiar donor words on
the opposite parity, keeping role and width. LOCAL mixes JOIN with
their normalized empirical distribution using m/(20+m). OTHER mixes
the same JOIN with off-fold empirical complete-word counts at the
same scalar weight. JOIN receives no mixture. LOCAL_FACTOR uses
the same actual donor law and weight with the unmultiplied product
base. Short and single-candidate cells remain. Every model's support
and sum are checked. Derive both conditional halves by exact marginal
projection from each joint law and verify both chain rules.

For context, compute independently weighted direction-only LOCAL and
OTHER forecasts using the same JOIN and restricting to the supplied
half. Their weight is n/(20+n) for n donors at the exact width, role
and fixed half. The off-fold arm falls back to that width and half
pooled over roles when needed. This diagnostic charges differences in
conditional mixture mass explicitly. The primary coherent comparison
keeps the complete width-role donor count m fixed for both opponents.

## Decision

Before aggregate outcomes require 200 familiar slots in 25 manuscript
groups per witness where the coherent LOCAL and OTHER laws differ.
Give groups equal weight. Score log probability in bits per familiar
slot for the complete law and each derived conditional. At each
resolution in both witnesses require LOCAL over JOIN and OTHER by
more than .02 bits at the point and every group deletion, with
positive lower fixed 95% bootstrap bound. Report the separate
LOCAL versus LOCAL_FACTOR contrast on the same scale.

Compute exact expected repeats as the summed pair products of
probability under independent draws from the four coherent laws. Only
pairs of familiar targets on distinct lines in each held parity enter.
All widths enter the denominator, with zero match chance across
unequal widths. Roles remain supplied for each slot. Require LOCAL
residual equivalence to ±1 per thousand eligible pairs at point,
deletions and both bootstrap endpoints in each witness. Draw 2,000
group resamples per comparison with seed 1962000 plus witness and
test offsets. If both score and rate judgements pass, report JOINT.
If the scores pass and rate condition does not, report SCORE_ONLY.
Otherwise report OPEN or UNASSESSABLE. Component contrasts retain
their own ranges. Different conditional mixture strengths and the
familiarity oracle limit comparisons to E1955; a rate mismatch only
constrains these explicitly fitted laws. There is no decoding claim.

## Qualification and execution

Require both invented paths to recover planted same-page preferences
in all three projections, reproduce full and conditional normalization
and the chain rules, and match independently computed cross-line pair
counts. Per-phase limits are 360 seconds, 512 MiB, 4 MiB result and 1 MiB
progress. Checkpoint by group. Preserve exact source and output receipts
and original partials. Retire unused passes after native failure,
without retry or backfill.
