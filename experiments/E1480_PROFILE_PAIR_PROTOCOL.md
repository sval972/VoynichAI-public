_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1480 — Persistent spelling profile versus sparse copying

4 November 2026, cycle 81 block 2. Prospective execution.
Candidate selection is in 20261104_CYCLE81_PROFILE_PAIR_DECISION.md.

## Question and different predictions

Words can resemble one another because a spelling profile persists
within a line or because one pair is copied. E1479's stationary
copying law improved overall word scores, missed unfamiliar words
and generated too few single-sign variants. E1142/E1150 establish
profile prediction gains, and E1143 preserves generator failures.
E1317 measures annotation sharing given lengths. This comparison
gives a persistent profile and sparse pair the same single-word
marginal. Their complete tail predictions can then distinguish
their dependence structures. Their historical causes and any
meanings remain unresolved.

## Sources, provenance and observations

Use the exact separate E1165 literal TRAIN frames and the E1142
derived TRAIN metadata frame, once each per phase. Six new passes
total. Bind the latter's previously recorded SHA256 from E1317
and E1386. The fresh history lookup returned UNKNOWN_IN_INDEX_COVERAGE.
Manual review identifies E1142/E1317/E1386 exposures and their
closed passes. The E1165 histories and E1479's closed four passes
are retained. This is reused adaptive TRAIN evidence.

Validate original page/group/fold identities, strict frame units,
unique loci and exact metadata joins. Reuse E1386's annotation
checks for unanimous A/B or uncertain/mixed groups. Query labels
are absent from every predictive function. Fit classes only with
other physical groups. Unclassified fitting groups contribute to
pooled lower-order spelling counts and to the unseen-word definition.
Keep all query groups. Drop the actual first word and supply the
original number of remaining words m. Score every remaining literal
spelling and its complete length. NOVEL means absent from all
off-fold tail tokens, classified only after prediction.

Before any fitting or scoring in either witness, require both
witnesses to have 800 novel words across 25 groups. In every fold
and class require five fitting groups spanning three other folds
and 100 tail tokens. A failure produces support only jointly.

## Identical word marginals

Use the qualified positive, properly stopped second-order word
law with one TAIL role and unchanged smoothing. B_A and B_B have
the same pooled zero/one-order counts from all off-fold tails.
Their second-order counts use only the corresponding known A/B
groups. This reuses E1142's common lower-order construction for a
new stopped-word observation law. No target count or word length
is a fitting feature. Both component laws allow unfamiliar words.

Let pi=(number of fitting A groups+1)/(number of fitting A and B
groups+2). Set Q(w)=pi*B_A(w)+(1−pi)*B_B(w). IID draws Q for each
word independently. PROFILE draws A/B once for a tail and draws
all its words independently from that component. PAIR uses the
E1479 stationary identity/substitution construction with Q as its
word marginal and permits at most one coupled pair per line.
All three laws therefore have exactly Q as each word's marginal.

The new Q differs from E1479's pooled B. Compare only the rivals
within this study when attributing a dependence gain. No original
E1479 fit, weights or generation result is replaced.

For PAIR, propose a uniformly chosen position and a different
uniform sign and accept the resulting b from a with min(1,Q(b)/Q(a)).
Detailed balance preserves Q. Fit IID/identity/substitution weights
by the existing concave likelihood and one independence pseudo-line,
using all off-fold complete tails. Preserve E1479's 1,000-update,
55-bisection and 1.01e−7 directional-optimum certificate. Its positive
IID weight guarantees complete support. No parameter menu is searched.

For PROFILE, update the hidden profile posterior only after each
previous tail word. For PAIR, integrate selected pairs with an
unseen endpoint to one under Q, using the full supplied tail count
in the pair denominator. Both return proper successive word
probabilities. No future spelling enters an incremental prediction.

## Fixed evidence and outcomes

Equal-group bits per literal word in ALL and NOVEL, with 2,000
paired physical-group draws. Seeds 1480000/1490000. Report three
contrasts, PROFILE−PAIR, PROFILE−IID and PAIR−IID. PROFILE wins
only if its first two contrasts have means >.01 and lower endpoints
PROFILE−PAIR rule and a positive >.01 gain over IID under the same
joint conditions. SMALL_GAPS requires every PROFILE−PAIR range
inside ±.01. Otherwise the predictive result is unresolved.

Generate 39 cohorts per law at the same supplied counts and fit
assignments. IID and PAIR share Q word draws, chosen slots and edit
variates. PROFILE receives one fresh profile draw and its own words
from the same independent cohort random stream. Seeds are witness
seed+1000+100*fold+cohort. Retain complete cohort hashes and exact
group repeat and one-substitution counts, with all original tail
pairs as denominator. Compare equal-group rates per 1,000 pairs.

A law passes generation only when both observed rates lie in its
39-cohort min/max envelopes and within two events of its cohort
means, in both witnesses. PROFILE_SUPPORTED or PAIR_SUPPORTED
requires its predictive win and this joint generation pass. A
predictive win with failed generation is PROFILE_PREDICTIVE_ONLY
or PAIR_PREDICTIVE_ONLY, preserving the failed adequacy criterion.
Otherwise report SMALL_GAPS or UNRESOLVED. Support failure is
UNASSESSABLE_SUPPORT with no fits or effects. These are adaptive,
conditional model comparisons, with related witnesses and finite
diagnostic envelopes. They establish no language or meaning.

## Verification and finite execution

Reuse E1479's stationary kernel, certified optimizer, original
scientific checks, and independent group draws. Producer obtains
mixture edit ratios from changed component factors and uses a
sequential profile posterior. Auditor uses complete alternative
word probabilities, explicit whole-prefix sums, and subtractive
fold counts. Verify normalization and identical single-word
marginals by exhaustive finite examples. Verify metadata isolation,
unknown-label handling, off-fold class fitting, cohort reproduction
and an owned pipeline before native reads. Numeric audit tolerance
is 1e−5 in fit parameters, 2e−7 in word scores and 1e−8 elsewhere.
Integers, membership, identities and cohort hashes agree exactly.

Expected 1–3 minutes local CPU, ten minutes maximum per phase.
Cap decoded result plus progress at 32 MiB per phase, each input
at 4 MiB. A generated word exceeding 128 signs stops the phase
without a replacement. Save each completed fold and preserve all
partials. The new progress writer uses the canonical encoder's
existing newline, preserving E1479's original files. No original
metadata, raw transcription, protected data, image, external source
or earlier verifier is opened. No failure authorizes a rerun.
Freeze code, qualification, sources and protocol in Git first.

This is the required second preparation action. Continue only if
the owned pipeline and bounds qualify, then execute this complete
registered comparison. Otherwise park with the missing capability.
