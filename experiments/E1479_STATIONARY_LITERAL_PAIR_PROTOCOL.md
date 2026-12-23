# E1479 — Does one stationary copying pair predict complete words?

4 November 2026, cycle 81. Prospective decision and study.

## Bounded candidate decision

Three candidate questions were checked against completed work.

1. Whole-prefix stopping memory overlaps E1172's closed initial
   substring/register scope and the parked stopping variations.
   Reject it as the next premise.
2. Exact word-form attestation at preserved local factors is
   already E1240/E1255. E1257 measured sparse informative support.
   Another threshold or class variant would reopen that problem.
   Park it without native access.
3. Select an open-vocabulary, stationary, sparse copying pair.
   E1374 links at most one pair but projects away unfamiliar words
   and fixes its selection probability. E1375 gives a capacity
   bound without selecting a predictive law. E1376/E1377 emit
   unfamiliar words under a family shared across all line slots,
   changing the common marginal through anchor emissions. Their
   fitted variants stay closed. The new premise links at most one
   pair while preserving the exact stopped spelling marginal for
   every literal word, including unfamiliar words. Fit the mixture
   only on other physical groups and require predictive and
   generative consequences together.

IID predicts independent words. COPY permits one literal repeat.
EDIT additionally permits a probability-preserving substitution.
An edit advantage over COPY on unfamiliar spellings would distinguish
that production law from literal reuse. A failed gain or generated
moment check constrains this exact sparse law. No result assigns a
language or establishes a historical copying process. The two
preparatory actions end with CONTINUE to qualified execution or
PARK on a qualification failure, with no further preparation chain.

## Fixed observations and word marginal

Four new passes on the exact separate E1165 literal EVA TRAIN
frames, one producer and one auditor per file. Use the existing
physical folds and all original line identities. Drop the first
word and supply the original tail count m, always at least two.
Predict every remaining literal word and its complete length.
Classify a target NOVEL after scoring by absence from the fitting
tail vocabulary. No target spelling is used in parameter fitting.
Require 800 novel tokens in 25 groups per witness before scoring
that witness. Related transcriptions and adaptively reused TRAIN
remain explicit limitations.

Fit B, the established positive, properly stopped second-order
word law, to off-fold tail tokens with one TAIL role. Preserve
its existing smoothing and alphabet. Every law has exactly B as
each word's marginal. No q/y or actual first word is supplied.
This is a conditional co-occurrence comparison at supplied count,
with B as its compact spelling baseline.

## New stationary kernel and line law

From word a choose one position and a distinct replacement sign
uniformly, giving proposal probability 1/(len(a)*(A−1)). Accept
the replacement b with probability min(1, B(b)/B(a)). Otherwise
retain a. This Metropolis kernel T preserves B exactly, because
the proposal is symmetric within a word length. Word lengths are
unbounded under B. The kernel itself preserves the chosen word's
length. Its diagonal includes every rejected proposal.

For each line choose IID, literal copying, or T editing with
weights w0,wI,wT. A coupled component chooses one ordered pair of
distinct tail slots uniformly, draws its first word from B and
its second from I or T. Other slots draw independently from B.
Detailed balance makes the unordered pair likelihood symmetric.
The full line likelihood relative to IID is
`w0 + wI*mean_pairs(I(a,b)/B(b)) + wT*mean_pairs(T(a,b)/B(b))`.
Every line contains at most one coupled pair. COPY fits wT=0.
EDIT fits all three weights. IID fixes w0=1.

Fit weights by concave mixture likelihood on the other-fold
complete tail lines with one fixed independence pseudo-line.
This is a Dirichlet(2,1,1) MAP term for EDIT, or (2,1) for COPY.
It ensures positive IID weight and finite literal scores. Use
pairwise coordinate ascent, 55-step bisection per update, at most
1,000 updates. Require the maximum directional derivative per
training line including the pseudo-line to exceed its optimum
by no more than 1.01e−7. Failure preserves the original partial
and closes unused passes. No alternative optimizer is authorized
after native failure.

For incremental scoring at prefix k, only its C(k,2) observed
pairs change the likelihood ratio. Pairs with an unseen endpoint
integrate to one. Take successive normalized prefix differences,
using the full supplied m in the selection denominator. This
charges every word without a future spelling oracle.

## Joint outcome and generation

Primary paired contrasts are EDIT−IID and EDIT−COPY in both ALL
and NOVEL. Require means >.01 bits per literal word and lower
95% resampling endpoints >0 in both witnesses. Report COPY−IID
and every failed component. Equal physical-group means, 2,000
paired draws per witness and stratum, seeds 1479000/1489000.
Fitting uncertainty and adaptive selection are outside these
fixed-score descriptive ranges.

Generate 39 independent cohorts for each of IID, COPY and EDIT,
with the same original supplied tail counts, fit assignment and
physical groups. Share base draws, selected slots and random
variates across the three laws. Seeds are witness seed+1000+
100*fold+cohort. For each cohort retain hashes of complete draws
and exact per-group literal-repeat and one-substitution pair
counts. Denominator is all tail pairs. A single substitution
requires equal lengths and exactly one differing literal sign.
Average group rates per 1,000 pairs. EDIT must put both observed
rates inside the 39-cohort min/max envelopes and within two of
each cohort mean in both witnesses. The finite envelopes concern
this frozen conditional generator. They are separate from the
group resampling ranges. COPY and IID rates are controls.

EDIT_SUPPORTED requires all score and generation criteria.
Otherwise UNRESOLVED, or UNASSESSABLE_SUPPORT on a failed support
gate. Preserve diagnostic results without selecting a favorable
stratum. A positive result would still require distinction from
other sources of line dependence before a historical claim.

## Verification, source history and bounds

History lookups on the exact two hashes precede registration.
Manual E1165/E1374–1377/E1478 review identifies reused TRAIN
exposure and their closed passes. No freshness follows from
an index miss. Only the new four passes are activated here.
No raw transcription, protected source, image, external access,
old payload/verifier replay or publication is part of this scope.

Reuse qualified spelling rows, frame validation and separate
bootstrap implementations. Producer updates only the affected
spelling factors. Auditor recomputes every complete alternative
word probability and subtracts held-fold counts. Qualify finite
normalization, detailed balance, unchanged word marginals, exact
prefix integration, optimum certificates, identical random draws,
source isolation and output envelope before data. Audit numerical
tolerance is 1e−5 for weights and optimum gaps, 2e−7 for word
scores and 1e−8 for remaining floating summaries. Identities,
integers, membership and generated hashes must agree exactly.

Local CPU expected 3–8 minutes total. Maximum ten minutes per
phase and 32 MiB combined decoded result plus progress per phase.
Checkpoint each completed fold in an exclusive progress journal.
Stop at a generated word of more than 128 signs, preserving the
partial without forced stopping, redraw or censor replacement.
Keep every failure and retire unused passes. Register tested code,
owned qualification and histories in Git before native reads.
