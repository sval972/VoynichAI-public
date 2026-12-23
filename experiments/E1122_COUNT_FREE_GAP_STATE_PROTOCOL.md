# E1122 — Predict the complete spacing mask without a supplied word count

27 October 2026. Cycle5 block1. Prospective before new graph/count-free code or
outcomes. Derived TRAIN only, no raw source/image/holdout. E1120/E1121 same-k
comparisons and all earlier failures/partial scopes remain closed and unchanged.

## Scientific decision and bounded prior-work check

E1120 favors a word-based conditional mask law over independent local graphic
gaps. E1121 shows empirical whole-word spelling memory is not needed for that
advantage: the stopped short-character comparator does slightly better. Both
receive the exact number of words. Does the short-state advantage survive when
that number must also be predicted?

One candidate question chosen by the cycle4 review. E003/E008/E009–E011 preserve
measurement and supplied-boundary limits. E700–E704 are constructed key/word-cut
controls, not native count-free prediction. E1120/E1121 target same-k masks and
do not answer this question. No new gap context, word mixture or q-weight search.
The source-free graph identity below serves this native test, not a separate
generic finite-state challenge or an extra E-number.

Positive outcome favors this specified short-state cut process over the fixed
independent local gap process on actual count-free masks. It does not establish
historical word units, meaningless writing, grammar or a language. A failure
closes this stop/count/version; no geometric-parameter or length-prior rescue.

## Inputs, supplied information and two explicit mask laws

Only frozen E1120v2/E1121 model snapshots and derived per-line TRAIN source/group/
fold identities, original glyph streams and masks. Use both original strict native
ZL/IT EVA views, all2257lines and unchanged five physical-group folds. Reuse raw
source verification by hash; no E030/raw cache, new source or protected body read.
Bind both complete manifests and code/input seals. Keep uncertainty/negativegroups.

Both predictions receive ONLY the nonempty original unspaced EVA line s, with
its length implied. Actual word count, word lengths, original cuts and first
word are not arguments to either predictor. They are evaluation targets only.
All 2^(L-1) binary cut masks are included, including counts1and2; no minimum or
exact held word count is conditioned upon. The source was selected originally
for lines with at least3tokens, so conclusions remain explicitly selection-limited.
No claim about excluded short/uncertain/nonprose lines is made.

**GAP4_FREE:** unchanged E1120 fitting counts and unconstrained per-gap g_i from
the same unspaced four-glyph contexts. Independent Bernoulli cuts now directly
define a normalized law over ALL masks: product_i g_i^b_i(1-g_i)^(1-b_i).
It no longer conditions on count. Conditional same-k scores are not substituted.

**STATE_FREE:** unchanged E1121 proper LM_ONLY_QY complete-word law, including
the SAME matched first/noninitial q-event masses and stopped-order2 counts.
Charge a geometric line word count: P(k)=rho(1-rho)^(k-1), k>=1, where
rho=(2N_fit_lines+1)/(2N_fit_words+2). Nfitlines is the frozen other-fold line
identity count, Nfitwords the sum of its archived word frequencies. No held
count or per-page feature enters rho. This is fixed Beta(1/2,1/2) stop/continue
smoothing, not a learned historical layout process or a tuned count prior.

For a candidate mask, weight is that geometric term times all complete LM_ONLY
word densities. Normalize over every mask of the SAME unspaced stream. Given any
fixed k this distribution must equal original E1121LM_ONLYsame-k law, since the
geometric factor is common. Count-free probability and word-count calibration
are new predictions; no old mask score is rerun or overwritten as confirmation.

## Exact local cut-state representation and independent rival implementation

Let b_i mark a cut before glyph s_i for i=1..L-1, with b_0=1 fixed. Let I(u)
be the qualified nonempty LMfirst-unit probability and T(context,u)/E(context)
the original unit transition/EOS probability. Let H_i(u) be E1121's fixed q-event
reweighting factor for a word beginning at i: original mixture first-q target
at0, original preceding-y target afterward, divided by LM's own event mass.

Initial factor is rho*I(s_0)*H_0(s_0). At each i>=1, previous context c is
(START,s_(i-1)) if b_(i-1)=1, otherwise (s_(i-2),s_(i-1)). The 2x2 potential is:

- b_i=0: T(c,s_i).
- b_i=1: E(c)*(1-rho)*I(s_i)*H_i(s_i).

Finish with E(c_final), using START for a singleton final word and the last
two glyphs otherwise. Expanding each complete segment shows how its initial,
within-word and EOS factors should occur exactly once. Verify that this product
equals the original stopped-word product times the geometric factor for every
small mask and native observed mask, including consecutive cuts/singletons.
This identity is a declared prospective mathematical prediction, not a discovered
physical writing sequence or proof about meanings.

Production uses a two-state log-domain forward/backward calculation over adjacent
gap states. There is no lexical table in its mask weights and no held count
state. Normalize, derive every marginal cut probability and expected word count
1+sum_i P(b_i=1). Preserve all potentials/first/end factors and full-mask score.
Prediction API takes glyphs only; target cuts are supplied to a separate scorer
after normalized predictions have been made. No target-count pruning or rescaling.

Independent auditor uses the qualified original segment LM_ONLYweights with
rho/(1-rho) factors and an unrestricted semi-Markov sum over all endpoints, not
the production graph recursion. Independently derive cut marginals from prefix/
suffix segment sums. As a separate post-output-freeze identity control, a count-
augmented graph calculation must match E1121's same-k probabilities/marginals;
held k used in this AUDIT CONTROL cannot enter count-free prediction.

## Frozen primary, joint checks and interpretation

Primary STATE_FREEoverGAP4_FREE complete-mask gain>.01bits per available internal
gap and lower2.5%whole-group bootstrap>0 in BOTH witnesses. Sum line losses/group
and divide by available gaps, then equal physical groups.2000paired draws
random.Random(1122), reset perview, no refit. Show pooled and every group/fold,
all negative contributions and resampling limits, with adaptive TRAIN caveats.

Two joint checks in BOTH witnesses:

1. STATE_FREE equal-group marginal-cut Brier per available gap strictly lower.
2. STATE_FREE equal-group squared error of expected word count strictly lower.
   For count error average (E[k]-actual k)^2 per line WITHIN group, then equal
   groups. Show signed expected-count bias descriptively. No MAP/picked mask.

COUNT_FREE_STATE_SUPPORTED only if all pass; otherwise CRITERION_NOT_MET. This
tests the fixed independent-gap versus stateful-gap laws, not every local rule
or an entire language family. The state law may still miss other manuscript
properties. A computational partial is unassessed, never repaired by a new count
law, sample, tolerance or restricted mask universe.

## Qualification and finite execution

Register source/protocol identities before new implementation, code/tests before
native predictions. Reuse qualified LM/EOS/q-event and E1120/E1121 count instruments.
Source-free exact rational graph/segment products, all small masks and probability
sums, first/end/singleton/consecutive-cut cases, forward/backward marginals and
expected count, fixed-k equivalence, proper geometric prior, support refusals,
source/fold isolation, and target-count noninput tests. Qualify the actual count-
free comparison, not another artificial decipherment puzzle.

Native audit must check every original identity/count/rho, graph factor versus
segment weights, complete-mask normalizer/score, marginal and expected count,
group metrics and all paired draws. All discrete/count identities exact; factor
logs/line bits/group losses within1e-9 absolute, cut marginals within1e-10. Preserve
positive EOS and geometric support. No post-outcome tolerance/code changes.
Save model/count identities, potentials, per-line predictions/scores, frozen
outputs and independent receipts. Reused baseline counts do not make new evidence
independent or pristine.

Local CPU only, expected<2minutes producer/<3minutes audit,900seconds/phase and
128MiB new outputs. Per-line checkpoints/no overwrite, no restart on observation
timeout. Notify before long work, check account before/after block. After at most
two preparation blocks execute or park; no indefinite apparatus. Plain-language
report, records/local commit/next justified action. No new source/installation,
image/VAL/FINAL/providerTEST, alphabet change, contact/cloud/push/publication/reset.
