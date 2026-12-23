# E1997 — Can a shared spelling state restricted to two variants explain the repeat mix?

## Scientific decision

E1991 excludes one fixed degree-capped edit kernel and exact seeds.
The next comparison allows the spelling choices within each seed
to be arbitrary. The observable constraint concerns how many
variants each shared random seed can emit while preserving the
assigned complete-word marginals. It distinguishes two-variant
closely linked emissions from states that may give positive
probability to additional spellings. These are vocabulary
probabilities, not a number of tokens copied or a reading rule.

E1757–58 bound raw triple effects of exact anchors on a different
aligned frame. E1984 and E1988 couple disjoint pairs of slots.
Here every seed may affect all slots in a held part, and the
restriction is on its emitted vocabulary. E1991 tests a particular
edit kernel. No old capacity verdict is changed.

## Only numeric input

One producer and one auditor pass on the original compiled
E1991 producer archive at SHA256
`ecf5bc45c272ce8d7c5236dc71f6a43fe83ca4cbb072c4f7812b58558293c059`.
Use numeric identities, exact counts and bounded coefficients only.
Literal SHA history reports UNKNOWN_IN_INDEX_COVERAGE. Reconcile
identity and earlier exact pass closure with the E1991 audit. No older
input, manuscript, historical, protected, image, outside or other
archive body. Verify later with new outcomes and journals only.

## Mechanism and necessary restriction

Keep E1991's exact packed marginals q_r, common available mass b and
R proportional to the pointwise minimum of q_r. On each held
page-parity draw an arbitrary finite collection of independent
random emission distributions P_j, each of mean R. Let the
nonnegative weights alpha_j be fixed for this part and sum to at
most b. The conditional role law is q_r + sum_j alpha_j(P_j−R).
Both role marginals and total mass are preserved. Treat b=0 as no
shift. Slot draws are independent given the state. Weights and
emission distributions can vary by part and witness.

The cross-role increase in the probability of an event equals
sum_j alpha_j^2 times its same-state increase over R times R.
For any P supported on at most two forms, exact equality has
probability at least one half. Distinct one-edit relatives make
up at most the complementary probability. Thus the gain in
near relations minus the gain in exact equality is at most
b^2 * max(0,R_exact−R_near). This is a favorable upper bound
even when the direction and size of each allowed edit are free.

For arbitrary P, let tau be the mass outside its two most
probable forms. Its exact equality probability is at least
(1−tau)^2/2, and its near probability is no greater than the
remaining probability. Its near-minus-exact contribution is
therefore bounded by 2*tau−tau^2, which is at most 2*tau.
If the observed lift is beyond the two-variant cap, half the
excess gives a conservative lower bound on the correspondingly
weighted sum of alpha_j^2 E[tau]. This is conditional on the
same common R and validity cap. It neither estimates which
states contribute nor identifies a chosen number of variants.

## Frozen comparison

Read only the 183 page rows and 252 parts of the original numeric
scope, preserve original groups and separate both witnesses. Use the
existing 30,633 and 220,169 cross-role opportunities. For each part
compute observed minus independent near-union minus exact rate.
The exact-anchor coefficients in E1991 give 1−R_exact and
minus each disjoint near-event probability. Obtain a conservative
upper endpoint for R_exact−R_near by subtracting the lower
exact-anchor coefficient from one and adding the upper near
coefficients. Negative endpoints are capped at zero for maximum
possible activation. Use exact integer numerator sums per group,
the same cross-role pair weights within groups, and equal physical
group weights between groups. No changes to source outcomes.

Need 5,000 opportunities in 25 groups in each witness. Apply
a one-per-thousand practical margin and 2,000 fixed group
draws and all one-group deletions. A positive residual beyond
the optimistic cap excludes the two-variant emission class in
that witness. Report the joint decision, any smaller-witness
uncertainty, and the conservative necessary outside-two mass.
Failure to exclude leaves the family open with no construction
or evidence for the specific state.

## Qualification

Test exact synthetic emissions with one, two and more variants,
sign-crossing bounds and separate numerator/ratio reconstruction
of the archive-style cap. Validate complete supported owned paths.
Check fixed source roles and freeze before two serial local runs.
90-second and 256 MiB cap per phase, per-group progress files.
Preserve any failure and retire unopened passes with no backfill.
No original sources or corpus in verification.
