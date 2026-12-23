# E1483 — Does copying add information within a shared profile?

5 November 2026, cycle 81 block 5. Prospective TRAIN comparison.
Candidate decision is in 20261105_CYCLE81_PROFILE_COPY_RESIDUAL_DECISION.md.

## Scientific distinction and prior work

E1480/E1481 favor a profile shared through a tail over a sparse
copying pair. E1482 retains the contrast after lengths are supplied.
E1479's sparse pair gained mainly through exact reuse against a
pooled spelling baseline. Test whether direct copying or editing
predicts more once the shared profile is present in every rival.

PROFILE uses coherent spelling without a direct pair. COPY adds
one identity pair within the profile. EDIT adds one identity or
substitution pair. Productive editing predicts a gain over both
alternatives on ALL and unfamiliar words and closer generated
repeat/variant rates. Coherence alone predicts little residual
gain. Literal reuse can help familiar words without improving
unfamiliar spellings.

E1374/E1375 used projected sparse pairs and capacity. E1376/E1377
shared a latent anchor across all slots and changed their word
marginal. E1479 used a single pooled stopped law. The new composition
draws the established profile before selecting a pair. Keep the
uniform substitution proposal and all old versions closed. This
registers one combined version and no new edit-type/weight menu.

## Source scope and fixed profiles

Six new derived TRAIN passes, one producer and one auditor on each
exact E1165 literal EVA frame and the E1142 annotation frame.
Fresh known-hash histories and manual E1480–1482/E1317/E1386 review
identify reuse and exhausted original budgets. No old source budget
or native verifier is reactivated. No protected, raw, image,
external or prior native result payload is included.

Reuse E1480's exact physical folds, annotation joins, eligible
tails, alphabet, common lower-order counts, class second-order
counts and fitting-group prior. Drop the actual first word and
supply only the original tail count m. Query annotations stay
absent. NOVEL is absence from off-fold tail vocabulary, classified
after scoring. Keep all original identities, exclusions and words.
Before fitting either witness require 800 novel words in 25 groups
per witness and five fitting groups, three folds and 100 words for
each class/fold. A failed joint gate gives support only.

## Joint laws and fitting

Every law draws z from the fixed A/B profile prior once per tail.
PROFILE draws all m words independently from B_z. COPY or EDIT
selects a mixture component, then at most one uniformly chosen pair
of distinct tail slots. Identity copying draws a from B_z and
sets the other word to a. Substitution draws a from B_z, proposes
a uniform position and distinct uniform sign, and accepts b with
min(1,B_z(b)/B_z(a)), otherwise retaining a. Other slots draw B_z.
Detailed balance preserves B_z. All three therefore have the same
original word marginal Q after mixing profiles.

COPY fits two weights, PROFILE/identity. EDIT fits three weights,
PROFILE/identity/substitution. Share the weights across A/B and
all tail counts within a fitting fold. For each fitting line,
integrate the profile before forming the component likelihood
ratio. The copy and substitution columns are their pair-ratio
averages, weighted by the line's profile posterior under PROFILE.
Mixture likelihood is concave in the weights. Use the E1479
pairwise simplex estimator with one PROFILE pseudo-line, at most
1,000 updates, 55 bisections and a 1.01e−7 directional optimum
certificate. A positive PROFILE weight ensures complete support.

At a query prefix, integrate each component profile's word density
and pair factor. Pairs with an unobserved endpoint integrate to one.
Use the full supplied m in every pair denominator and only earlier
spellings in prediction. Mix profiles at each prefix before taking
successive likelihood differences. The first tail word has identical
probabilities in all laws. Complete word lengths are predicted.
This test does not supply E1482's length vector.

## Frozen prediction and generation criteria

Report EDIT−PROFILE, EDIT−COPY and COPY−PROFILE in ALL and NOVEL,
equal physical-group bits per literal word. Use 2,000 paired group
draws, seeds 1483000/1493000. The primary EDIT criterion requires
both its contrasts to have means >.01 and lower 95% descriptive
resampling endpoints >0 in both strata and both witnesses. COPY's
gain is a fixed diagnostic. Preserve all failed components and
use 1e−10 bits per word as the group sign-count tie tolerance.

Generate 39 cohorts per law at the original supplied tail counts
and fit assignment. Share the profile draw, base B_z words, chosen
pair and all edit variates across laws. Seeds are witness seed+1000+
100*fold+cohort. Keep exact group literal-repeat and one-substitution
pair counts and complete cohort hashes. Denominator is all original
tail pairs, with equal-group rates per 1,000. A substitution requires
equal length and exactly one differing literal sign.

A law passes generation when both observed rates lie inside its
39-cohort min/max envelopes and within two events of its cohort
means in both witnesses. EDIT_SUPPORTED requires its full primary
score criterion and joint generation pass. EDIT_PREDICTIVE_ONLY
records that score criterion with failed generation. Otherwise
UNRESOLVED, or UNASSESSABLE_SUPPORT at the earlier gate. No partial
success substitutes for the joint criterion. Existing generation
failures and the adaptive, related-witness exposure history remain.
No result supplies a language, meaning or historical copying event.

## Qualification and finite execution

Before data, exhaustively verify finite normalization, every word
marginal and prefix integration. Check zero copying reduces to
PROFILE and equal profiles reduce to E1479's sparse pair. Compare
the generalized estimator with the original estimator in that limit.
Exercise complete owned fitting, incremental scores and cohorts.
Continue at this second preparation action only if qualified,
otherwise park without native access.

Producer accumulates profile prefixes and integrates per-profile
mixtures. Auditor explicitly sums prefix word log densities and
integrates pair ratios under the prefix profile posterior. Reuse
independent off-fold counts, full versus changed-factor replacement
probabilities and separate group draws. Numeric tolerances are 1e−5
for fit parameters, 2e−7 for word scores and 1e−8 elsewhere. Identities,
membership, integer cohort counts and hashes agree exactly.

Expected 1–3 minutes local CPU, under 8 MiB stored results, with ten
minutes and 32 MiB decoded result plus progress per phase. Inputs
are bounded by 4 MiB each. Record each source before reading and
checkpoint completed folds. A generated word beyond 128 signs stops
the phase without a replacement. Preserve partials and retire unused
passes on failure. Commit code, protocol and qualification first.
Close this exact combined version afterward and review cycle 81.
