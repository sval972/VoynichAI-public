# E1579 — Persistent grammar preference within a line

The [decision packet](20261107_PRODUCTION_STATE_DECISION.md) distinguishes a
line-level preference for a grammar choice from local reuse of word identities
and from a generic latent tendency of the same form. Compare GRAMMAR, PLACEBO
and the unchanged role-sensitive productive page spelling law BASE. This is a
structural production comparison. It supplies no physical or semantic units.

## Inputs and supplied information

One new pass per phase on the two E1165 strict TRAIN frames, E1142 role/join
metadata, E1570 canonical grouped-count bundle and E1494 frozen NormalWord
structure. Check the compile certificate and count of distinct words including
epsilon from E1495. Keep witnesses separate. Validate all 682/1,575 rows,
5,000/12,676 tail words and 43/45 groups. Use original five physical-group folds
with E1480 A/B and E1575 role-sensitive q fits only in the other four folds.
No target class labels, word identities, lengths or marks are supplied. Supply
line tail count and layout. Omit the actual manuscript word one entirely.
Predict all visible tail spellings in order from the causal prefix. No original
grammar source, numeric production weights, examples, raw transcription, image,
protected data, prior phase rerun, or external retrieval. The accepted grammar
is historically manuscript-informed, so all results are adaptive.

## Matched normalized laws

The same BASE page class filter updates on each observed or generated earlier
word in all three laws. Within each class and exact scaffold of two lengths and
two edge marks, define the finite eligible bucket as off-fold vocabulary words
with a unique accepted NormalWord parse. Check the span projection against the
independent production-count parser. GRAMMAR's indicator g is one for an accepted
word with exactly one MantleCore span of at least two EVA characters, zero for
other accepted words. Other words, including unseen spellings and rejected
forms, use BASE exactly. No dynamic stock or lexical donor additions.

Let B_z(w) be the base word probability in a class, and c the probability of
g=1 conditional on its eligible bucket. Each line has one unseen fair sign s
that persists over all its words. Given s, multiply eligible word probabilities
by `1 + eta*s*(g-c)`. The bucket mass, entire outside stock and scaffold masses
match for either sign. At a fresh line the averaged one-word distribution is
BASE, conditional on the common page prefix. After observing words, the sign
posterior can yield different spelling predictions. Page profile class is still
updated by BASE, so the sign mechanism is distinct from changing class profiles.

PLACEBO uses exactly the same bucket, c, sign and eta. Allocate the mass c
along a deterministic word permutation ordered by SHA256 of fixed domain
`E1579-production-placebo` plus NUL and the spelling. Label each word by the
fraction of its probability mass that falls inside that interval. This keeps
the same weighted feature mean and uses one soft threshold word at most per
class/bucket, which can slightly reduce variance. No claim that this matches
every shape statistic or every possible nongrammar partition. Immobile buckets
stay BASE. In simulation choose the common base class, q and word, then when a
draw lands in a mobile eligible bucket resample within it with the tilted mass.
This implements the same law and uses no future scaffold information.

Predict at each prefix by integrating both signs and updating their odds.
Choose one shared eta per fold from 0, .125, .25, .5, .75 by maximizing the
sum of log densities of the equal GRAMMAR/PLACEBO complete-line mixture on
off-fold data, relative to BASE. Use the smallest rate within 1e-10 nats of the
maximum. Report all fitting values. Eta zero makes both alternatives BASE.

## Gates and decision

Before fitting eta or scoring either witness, require complete observed
grouped-count coverage, E1480 class and novel-support gates, and at least 15
groups with same-page cross-line opportunities. Require at least 30 lines in
15 groups per view with two mobile bucket positions in one class and at least
one position whose bucket's coefficients differ from PLACEBO under either
overall sign convention by more than 1e-8 somewhere. This support condition
uses target scaffolds only and no observed grammar feature, sign score or
model gain. If support fails, retire effects and report both gates.

Predictive winner requires more than .01 equal-group bits per original tail
word and positive lower central 95% paired group endpoints over both alternatives
in both views. Use 2000 fixed-score draws with seeds 1579000/1679000. Report
all contrasts for all words and fitting-unfamiliar words. Unfamiliar scores
are algebraically BASE under the common filter and finite eligible stock, so
they are a verification diagnostic and cannot establish unfamiliar prediction.
SUPPORTED also requires every original E1575 generation screen in both views.
A score-only win is PREDICTIVE_ONLY; no winner is UNRESOLVED_PRODUCTION_STATE.
No generation or secondary metric can replace the primary comparison.

Use 19 cohorts per law and witness, seed view seed + 10000*fold + cohort.
Unchanged E1575 word familiarity, between-line exact repeats, line repeats,
one-substitution relatives, and joint-length ordering, same margins and
denominators. Report a descriptive extra proportion for grammar-label agreement
in nonadjacent pairs of different accepted off-fold-vocabulary words more than
one edit apart with different q/y-stripped cores. The denominator is those
eligible pairs only, kept per group. No statistical decision or extra
qualification depends on this measure. Retain all original score rows,
including groups without such pairs. The baseline predicts no layout/counts.
Fixed-score intervals omit refitting, adaptation and common reading errors.

## Verification and operations

Owned controls include 10,000 direct prefix checks, complete normalization, both
known-answer rivals on 5,227 words, IID zero-rate control, and invariant outside
stock. The actual productive forecast and generation, span/count parsers, and
both finalizers pass on invented data. Audit uses separate prefix summation,
overlap allocation, grouping, class fits and resamples, with the same sampler
primitive. Require exact certificates and cohort hashes and 1e-10 float
tolerance. Local CPU expectation two to eight minutes per phase. Hard 900 s,
1 GiB peak, 32 MiB result and 16 MiB progress cap per phase. Freeze both phases
at the same commit. Exclusive start/source journals and fold/cohort checkpoints.
Preserve failures. No native rerun, further preparation or gate tuning. One
verification-only serialization correction may inspect retained complete outputs
with no new input pass or scientific/tolerance change. Close all new passes
after result or failure.
