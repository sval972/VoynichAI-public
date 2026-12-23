# E2151. Triple direction at one common asymmetric pair distribution

## Question and related results

E2149 preserves a direction gain when stationary
word-internal fragment flows are balanced without
word-specific wraps. E2150 finds that the directed
fit loses to a separately fitted reversible model
when the two share exactly the same symmetric ordered
pair probabilities. Its exact reversal twin also
wins on unfamiliar words. That symmetric constraint
changes the pair budget as well as holding it common.

Can direction add information beyond a complete pair
distribution that is itself directional? A shared
asymmetric distribution removes the pair-composition
difference between the compared laws while allowing
actual opposite pairs to have different frequencies.
A symmetric triple preference is a rival. Its fitted
asymmetry can come entirely from the constraints
needed to reproduce the common pairs. An extra model
with no triple preferences supplies a simpler
comparison at the same pair distribution.

## Exact source boundary

One producer and one independent auditor pass on the
strict E008 derived TRAIN archive
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Keep the same 5,000/12,676 original noninitial word
slots, exact documented grouped spans, source roles,
same-page order and five physical-group folds.
Fit ZL and IT separately using only other physical
folds. No change to widths, codes, admissions or
witness assignments.

Literal lookup.
Manual history includes E2089, E2090, E2132/E2133,
E2134, E2148, E2149 and E2150. Previous exact passes
stay closed. The index miss supplies no fresh
material, independence or permission. No other
numeric result archive, raw, image, historical,
outside or protected data enters this trial.

## Common directional pair target

Use E2149's unchanged true open triple and adjacent
pair counts and positive common symmetric prior.
Take that experiment's minimum pooled completion
of the directed open counts, add its unchanged prior,
and normalize the outgoing pair distribution to P.
Its outgoing and incoming pair probabilities agree
by the stationary fit certificate. P can be asymmetric
under exchange of the two signs. Its single-sign
incoming and outgoing margins are identical. Record
the difference between P and its transpose. Compare
all target probabilities numerically between producer
and auditor. Their independent balanced-completion
arithmetic can differ in the last floating-point bits.
The initial invented mismatch from requiring an exact
floating-point checksum is preserved. This correction
changes the audit record only, with no native reads.

Build two triple input tables from the same original
open triples plus the original prior. Leave one
directed and use the reversal mean for the other.
For each middle sign b, project both positive input
tables onto row marginals P(a,b) and column marginals
P(b,c). These have the same total since the
single-sign incoming and outgoing margins agree.
Use the same minimum KL criterion as E2150. Retain
direct producer and log-domain auditor arithmetic,
at most 768 iterations and maximum relative
marginal error 2e−13. Check the log scaling
factorization within 5e−11 and the common pair
replay within three times the relative tolerance.

DIR_ASYM fits the original directed input. SYM_CORE_ASYM
fits the symmetric input. The latter generally has
directional triple probabilities after projection.
Its log asymmetry in opposing triples must separate
into row and column terms induced by the margins.
Check that the difference of the log weights in
opposite directions equals the difference of two
single-end log potentials at each pivot, within 1e−10.
This certifies the absence of additional asymmetric
triple interaction in the input preference.
A strictly reversible stationary process could not
keep this asymmetric pair distribution.

PAIR_PRODUCT uses P(a,b) P(b,c) divided by the
single-sign probability of b. It preserves both
pair margins. Its continued next-group probability
depends only on b. DIR_MIN keeps the original E2149
minimum-completion directed flow. Also fit the two
E2150 projected laws under their exact common
symmetric pair budget, as DIR_COMMON_SYMM and
REV_COMMON_SYMM. These two replays are prespecified
comparators. The previous primary outcomes, their
exact paired reversal twin and old negative scopes
stay closed.

All arms inherit the same original start and stop
factors. The pair budget and stationarity statement
concern the continued-choice model. Sum all supported
latent group paths of each visible spelling. Keep
the exact calibrated role-specific width and
familiarity budgets, 48-width table, CAL_CLOCK and
TYPED2 like E2149 and E2150. Neither the current
word width nor its familiarity is supplied at
prediction time.

## Frozen decision and diagnostics

FULL requires 1,000 held words in 20 physical groups.
UNFAMILIAR requires 150 in 15. If DIR_ASYM over
SYM_CORE_ASYM and CAL_CLOCK is POSITIVE in both
views and both panels, the fitted directional
triple gain survives a common asymmetric pair budget.
If DIR_ASYM is equivalent or worse than SYM_CORE_ASYM
throughout, with SYM_CORE_ASYM above CAL_CLOCK in all
four cells, prefer the symmetric-core rival for this
comparison. Keep other outcomes OPEN_OR_MIXED or
UNASSESSABLE. PAIR_PRODUCT does not replace a failed
primary. It is a separate benchmark for dependence
on the preceding two fragments.

The other contrasts are SYM_CORE_ASYM over CAL_CLOCK,
DIR_ASYM and SYM_CORE_ASYM over PAIR_PRODUCT,
PAIR_PRODUCT over CAL_CLOCK, DIR_ASYM over DIR_MIN
and TYPED2, and DIR_COMMON_SYMM over REV_COMMON_SYMM.
Also report the paired change in the directed minus
symmetric-core score advantage under the asymmetric
budget versus the corresponding symmetric budget.
This diagnostic uses the same words, fit roles, raw
input and target-independent selection. Keep all
raw and adjusted direction terms.

Use equal physical-group bits per held word, 2,000
paired resamples, all deletions and .02 point margin.
Seeds start at 2151000 plus 1,000 per view, 100 per
panel and contrast index, in stated order. Include
the common unfamiliarity residual with .05 margin
and seed 2151600 plus the view offset, and same-role
exact-repeat residuals at .005 and seeds 2151500 plus
the view offset and model index. No generated sequence
or repeated-new-scope evidence is implied. These
are fixed-score ranges on adaptive TRAIN with
correlated recorded readings.

Qualify exact stationary unequal-pair examples,
the factorization of the symmetric input's induced
direction, positive known directional triple
alternatives at the same pair frequencies, independent
complete fitting/scoring and both full invented
paths. Run all 84 targeted regressions. Use local
CPU, hard 240 seconds and 768 MiB per phase,
8 MiB encoded results and 1 MiB progress. Checkpoint
each fit and group. Both exact phases close. Preserve
the original failure and retire unopened phases
if necessary after source start. No rerun or
calculation backfill.
