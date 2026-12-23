_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1545 — sequential repetition envelope with arbitrary starts and q policies

6November2026,cycle96block1. Selected in cycle95 synthesis. New TRAIN study,
not E1501start-strength, E1540solver, E1542gate or closed copy-rate/lag rescue.

## Plain-language question and explicit rivals

Does repetition exceed what the fixed productive spelling profiles can predict
even after giving the model its first scored word and the current word's q bit?
The new PROFILE_POLICY family may choose A/B arbitrarily from the entire past,
change class at every word, and use any history-dependent q-channel law. After
q and class are chosen, the remaining complete word is drawn from B_z(w|q).
The initial scored word can have ANY distribution; condition on its observed
identity. Supplied N remains fixed. No prior class weight, stationary word
marginal, coherent boundary strength or common class within a line is assumed.

WORD_IDENTITY_MEMORY can instead select a seen complete word directly, exceeding
the envelope when its B_z(w|q) mass is small. This is a mathematical rival,
not acceptance of the failed E1207/E1210/E1483/E1533 copying/depletion laws.
Misspecified B_z, identity-dependent selection, positional word laws and
measurement could also matter; a result cannot identify a historical cause.

## Finite prospective bound and information supplied

For tail W0,...,W_(N-1), give W0. At target t>=1 reveal only h=1[W_t startsq].
Before using its remaining spelling let S_h be UNIQUE earlier complete words
with that h. For z inA/B set

 p_z(t)=sum_(w in S_h) B_z(w) / P_Bz(q=h), p_upper(t)=max_z p_z(t).

Under any PROFILE_POLICY posterior/class choice, the probability that the next
word matches ANY earlier word is<=p_upper. Event R_t=1[W_t in earlierwords].
Every later copy counts ONEevent, regardless of number of earlier occurrences;
the word set is deduplicated. This is NOT unordered-pair counting or a fixed
one-/two-back event. Update history only AFTER computing the target's bound.
q is given; word length, final sign and all other spelling are predicted, not
conditioned. No future wordbag, full q/lengthvector, targetinterior or targetlabel
enters policy/bounds. Raw input is decoded once but computational conditioning
uses only declared history/currentbit. No chronological writing-order claim.

Exact Fraction word probabilities multiply original initial/continuation/EOS
factors on finitely many seen words. Infinite vocabulary is not truncated or
renormalized: every unseen word belongs to the complementary no-repeat event.
Enclose these exact fractions and all unique-mass sums/divisions outward; cap
by1only as a valid probability ceiling. Producer maintains incremental unique
mass; auditor reconstructs each seen-set mass from its members independently.
No infinite absorption, coefficient table, fitted policy, smoothing or search.

Identity-conditioned future stopping/selection can change B_z(w|q) and remains
outside. Giving N is not proof of a stopping rule. Arbitrary profile weights
need not equal the old prior, but the ORIGINAL B_z/count/class memberships are
verified and unchanged. No language, true prefix, physical word or sound claim.

## Prior distinction and frozen measurement

E1206/08 evaluate unconditional fixed-lag expectations, E1207fixed copying,
E1210/11 a fitted shared recurring-word law and fixed-lag prefix probabilities.
E179–188 already study ordinary caches/concentration. Here the max-class seen-
set envelope covers arbitrary history-dependent profile/q policies and gives
the first word. This is not a first-prefix/first-memory/new-cache novelty claim.
LR026's error guarantees do not automatically apply to adaptively exposed text;
this study reports an expected-moment constraint, not an e-value/p-value.

All2257original lines17676tailwords43+45groups, including zero/negative cases.
Original opportunities J=sum(N-1):4318ZL/11101IT, no line/role/word subset.
Actual manuscript word1 remains UNUSED; given W0 is its next retained word.
Sum observed R and conservative expected upper pergroup, divide by ORIGINALJ,
times1000; equal physical-group mean. Both means>2 =>
COHORT_SEQUENTIAL_REPEAT_OBSTRUCTION; ifboth descriptive95lower>2 also =>
GROUP_SENSITIVITY_ROBUST_SEQUENTIAL_OBSTRUCTION. Otherwise retaincohort-only.
Meansnotjoint>2 =>SEQUENTIAL_BOUND_UNRESOLVED, never profilepolicyadequacy or
memory unnecessary.2000exactfraction group resamples seeds1545000/1555000,
fixed fits, no alternate seed/margin/group pooling/wordlength/flag/cohort rescue.

## Exact sources, qualification and resources

Six NEW routine derived/owned TRAINpasses: eachphase both original E1165/v1
EVAframes and phase E1533fitcontainer, same exact SHAs as E1539 SOURCES in
registration. All original otherfold common/class digests/memberships/prior
verified. Originalprior recorded UNUSED for maxpolicy prediction; all other
container score/generation/depletion fields UNUSED. E1165/E1533 knownhistory
annotation/raw/image/protected/external or quarantined E1538body access.

Commit code before one owned qualification pass. Exact finite vocabularies and
all short prefixes verify deduplication, q-conditional denominators, arbitrary
mixture upper, zero/complete seen sets, arbitraryfirstword and memoryabovebound.
Producer sequential vsauditor product-of-factors word probabilities, incremental
vsdirect prefix sums, targetbody-before-bound isolation, wrongrole refusal and
original denominators. Full2257inventedline end-to-end producer/auditor with
group bootstrap/JSON, <=90s/256MiB each, result<=32MiB. Atmostoneowned block
then native/PARK; failure retains originals and closes unused scope, no rerun.

Native hard120s/512MiB/phase,64MiBdecoded/input/32MiBresult/16MiBprogress. Exact
GitHEAD/code/protocol/qualification/registration before native, no commits
between phases. IDs/counts/indices exact, conservative probability bounds and
normalized fractions<=1e-8, identical categorical outcome. No retiming/solver/
cohort/cap/source rescue. Verify/report/exposureclose/state/session/localcommit
then next justified action; a single failed test is not a global blocker.
