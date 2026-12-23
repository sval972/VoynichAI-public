# E1482 — Length patterns and residual profile spelling evidence

5 November 2026, cycle 81 block 4. Prospective TRAIN attribution.
Selection is in 20261105_CYCLE81_LENGTH_ACCOUNTING_DECISION.md.

## Question and completed constraints

E1480/E1481 favor a tail-shared spelling profile over one stationary
copying pair at identical unconditional word marginals. They predict
complete words, including lengths. A length-coherence account can
explain a small residual after supplying every word length. A profile
with additional glyph prediction can retain an advantage under that
conditioning. The question concerns this current model contrast.

E1155 establishes shape persistence for an earlier line law. E1316
conditions leaf/cohort spelling on whole length vectors. Reuse its
principle of mixing before dividing and the invariant_wordshape
contraction pattern, while preserving the different present rivals.
Their old grids stay closed. More fitted copying mechanisms and
another validation study rank lower until this attribution is measured.
This registers no claim about external novelty, meaning or language.

## Six new TRAIN passes and unchanged fits

Read the exact E1165 literal TRAIN frames and E1142 derived TRAIN
annotation frame once per phase, six new input passes total. Fresh
known-hash histories and manual E1480/E1481/E1317/E1386 review record
their extensive reuse and closed original budgets. Preserve split,
witness, glyph, source/locus, page, group and physical-fold identities.
Use only eligible TRAIN. No protected, raw, image or external input,
and no old native verifier or payload replay.

Retain the E1480 observations, all tails and supplied tail counts,
original five-fold fits, common lower-order counts, A/B second-order
counts, group-count prior, mixture estimator and stationary kernel.
Query annotations remain absent. The first actual word remains hidden.
Use the same joint support gates before fitting/scoring either view,
800 novel words in 25 groups per witness and five groups, three folds,
100 fitting words per class/fold. Unclassified groups contribute to
pooled counts and vocabulary. Require complete source/metadata joins.
Reproduce E1480's three published ALL score means within 1e−6 bits.

## Word-length propagation and exact conditioning

For each stopped component B_z, propagate its normalized nonempty
first-sign distribution through its original two-sign contexts.
At lengths 1–64, sum the mass ending at EOS. Retain the entire mass
continuing beyond 64 and verify stopped mass plus this remainder
equals one within 1e−9. Score no truncated or renormalized law.
Original admitted words have lengths at most 64.

Write b_z(L) for the resulting length mass and
q(L)=pi*b_A(L)+(1−pi)*b_B(L). The PROFILE length-vector likelihood
is the mixture of the products of b_z. In PAIR, both identity and
substitution preserve the selected length. Their selected-pair
length ratio is 1(L_i=L_j)/q(L_j). Mix the IID, identity and
substitution length likelihoods using the unchanged fitted weights.

For each complete law compute its word likelihood divided by its
own whole-vector length likelihood. These are normalized conditional
spelling probabilities. The unconditional single-word marginal is
still common Q. Conditioning on the entire length vector changes
the conditional marginals, which is part of the declared observation.
All future word lengths are supplied and future glyph identities
remain targets.

PROFILE starts from its class posterior given the complete length
vector and then updates from earlier word spellings, using component
word probabilities conditional on each word's length. PAIR keeps
the selected pair's length ratio until both words have been observed,
then replaces it with the original literal identity/edit ratio.
Normalize every prefix by the same full length likelihood. These
prefixes provide proper incremental conditional word scores.

## Frozen evidence, accounting and outcomes

Primary ALL contrasts are conditional PROFILE−PAIR, PROFILE−IID and
PAIR−IID in equal-group bits per word. Use 2,000 paired group draws,
seeds 1482000/1482001. RESIDUAL_PROFILE_ADVANTAGE requires PROFILE
over both alternatives to have means >.01 and lower endpoints >0
in both witnesses. CONDITIONAL_PAIR_ADVANTAGE mirrors PROFILE−PAIR
and requires PAIR over IID under the same rule. SMALL_CONDITIONAL_GAP
requires both PROFILE−PAIR ranges wholly inside ±.01. Otherwise
UNRESOLVED, or UNASSESSABLE_SUPPORT on a failed gate. No rescue grid.

Report original NOVEL conditional increments as secondary evidence,
using absence from off-fold fitting tails after scoring. The ALL
endpoint directly decomposes the full tail likelihood. Novelty is
spelling-dependent, so no length-likelihood component is attributed
to the novel subset and no separately normalized NOVEL law is claimed.

For every line and all three contrasts verify
unconditional gain = length-vector gain + conditional spelling gain
within 1e−8 bits. Reconcile equal-group means within 1e−9 bits per
word. Preserve whole length gains per line. Any allocation across
word slots used only for the ALL resampling denominator is numerical
bookkeeping. Keep the original unconditional scores, identities,
lengths, novelty flags, propagation masses and all failed outcomes.
No generation or adequacy claim follows from this attribution.

## Qualification, audit and bounds

Producer uses array contraction for lengths, a sequential profile
posterior and suffix sums of not-yet-observed pair length factors.
Auditor uses scalar forward summation, explicit whole-prefix profile
likelihoods and direct pair enumeration. Reuse independent fitting
counts, full replacement-word probabilities, the certified optimizer
and separate group resampling. Compare floats with 1e−5 tolerance in
fit parameters, 2e−7 in word scores and 1e−8 elsewhere. Integer
identities, support, membership and digests must agree exactly.

Before data, exhaustively enumerate finite alphabets for length
masses, conditional normalization, prefix integration and exact
decomposition. This also detects future-glyph leakage at fixed
lengths. Qualify the owned end-to-end pipeline and complete archive
round trip. Continue at this second preparation action only if
qualified, otherwise park without native access.

Expected 1–3 minutes local CPU and under 8 MiB stored results.
Hard ten minutes per phase, 4 MiB per decoded input, 64 MiB decoded
result plus progress per phase. Record each source before reading
and checkpoint completed folds. Preserve failures and retire unused
passes. Commit protocol, sources, code and qualification before the
single producer and auditor executions.
