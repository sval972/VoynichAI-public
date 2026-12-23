# E2190. Learned word-pair choice at an identical complete shape process

## Shared law and rival predictions

Use exact E2160 complete spelling law Q fitted on three
strict physical folds, separately for each EVA view and
original role. Shape s is typed width with opening q and
closing y flags. Its Q marginal B(s) includes the original
width-48 overflow mass. On original within-page same-role
adjacent words, fit counts C(s,t) of directed shapes.
A common positive Markov shape kernel is
G(t|s)=(C(s,t)+a B(t))/(C(s,*)+a), with infinity a giving
B. This predicts every target length/marker, including
overflow, and is common to both dependent word laws.

SHAPE draws the target spelling from Q(w)/B(t) within the
predicted shape. LEXICAL instead uses exact fitting counts
D(x,w) of next words given complete previous spelling x.
For the predicted target shape t, let D(x,t) be the
outgoing total. Its within-shape probability is
(D(x,w)+b Q(w)/B(t))/(D(x,t)+b), with infinity b giving
Q(w)/B(t). Unseen predecessors or unseen context/shape cells
use Q conditional exactly. The shared G does not depend on
previous spelling beyond its shape, so both dependent laws
have identical entire shape paths at every lag. FRESH is Q.
All word probabilities are normalized and positive.

Fit counts on the same three folds as Q. On the next
calibration fold choose a and b independently using complete
conditional log likelihood, averaged equally over physical
groups. Fixed candidates in tie-favoring order are infinity,
1024,256,64,16,4,1. Choose a for SHAPE versus FRESH, then
b for LEXICAL versus SHAPE at that frozen shape budget.
All calibration slots with a previous same-role word enter,
with a 300-opportunity/six-group gate in each rotation.
Actual target width, stock and shape are unknown to every
complete forecast. Initial page/role slots use Q exactly.

## Held scores and adequacy

Primary held full-word comparisons are LEXICAL over SHAPE
and over FRESH with .02-bit point, every-deletion guard and
positive lower 2,000 paired physical-group resample endpoint.
Require both in both views. Preserve full 5,000/12,676
word denominators and unfamiliar cohorts under the same
three-fold stock. Full requires 1,000 words in 20 groups,
unfamiliar 150 in 15. Unfamiliar LEXICAL minus SHAPE is
necessarily nonpositive when all fitted empirical targets
are known. Report that penalty and require its lower
range and every-deletion bound above −.02 for the joint
adequacy decision. This is an explicit finite-lexicon
limitation. Also report complete target probabilities
on unseen-predecessor and previously observed context
panels, without using them to replace the primary.

On original consecutive same-role triples use the E2170
shape-return geometry and original windows. Given the
actual anchor and intervening and returning shapes,
SHAPE's fresh within-shape law predicts an exact return
and a fitting-known one-sign event. For LEXICAL, exactly
sum over all possible intermediate spellings. Fitting
words that have an outgoing lexical context have explicit
mass, while the remaining total uses the fresh Q within
that shape. No actual intervening spelling is supplied.
Preserve all 4,514/12,121 denominator windows. Exact
and exact-or-fitting-known-one-sign companion residuals
have .002 per-window margin, 1,000 windows, 120 returns
and 20 physical groups. For joint adequacy the absolute
LEXICAL residuals must be equivalent in both witnesses.
The fitting-known union leaves other new variants outside
that event. Adjacent recorded exact rates are also reported
with 500 events/20 groups and .005 margin.

A primary win with every stated guard is a bounded joint
result. A primary score win with unmet adequacy is
PREDICTIVE_ONLY. Support failures, nonwins and boundary
strength infinity remain distinct. Parameters and Q stay
frozen after calibration. All fixed-fit ranges omit
fitting/selection uncertainty. No historical mechanism,
language or meaning is established by a relative win.

## Sources and execution

One producer and one auditor pass of exact strict derived
E008 `results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Preserve original E1711 roles, literal pages and ordering,
physical folds, uncertainty and both witnesses. No raw,
outside, image, other archive, alternative word boundaries,
protected data or prior numeric result payload.
[Prior scope check](20261118_E2190_CANDIDATE_DECISION.md).

Qualify proper shape and word row sums at finite known
vocabularies with a remaining open-vocabulary class, exact
marginalization at the original two-step geometry, distinct
calibration choices and both complete invented phase paths.
Verify emitted score, calibration and recurrence aggregates
independently and run 84 shared regressions. Expected local
under two minutes, 240 seconds and 768 MiB per phase,
8 MiB decoded output each, 32 MiB total, group checkpoints.
Preserve original failed phases and retire untouched passes.
No post-read retuning or rerun.
