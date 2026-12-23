# E1957 - Bound repeat frequency at unchanged probabilities and repeat identities

## Question

E1956 finds that squared probabilities from the local marginal
better predict the identity of observed repeats in three panels.
The fourth panel stays open, and the independent counts are
too low in all four. A distinct question is how much the rate
could rise while retaining both the one-slot marginal and the
squared relative likelihoods of the repeated spellings.

Test two scopes at exactly that requirement. A general pair law
has only the marginal and repeat-identity constraints. A static
shared spelling distribution additionally requires conditional
independence given the distribution. E1755 and E1770 studied
different shared-anchor mechanisms and broader input budgets.
E1956's conditional scoring does not establish that squared
relative identities must hold, so the new limits are conditional
on that named assumption.

## Sources and fixed scope

One producer and one auditor pass on the SHA-bound E008 strict
typed TRAIN archive and the compiled E1495 grammar. Both exact
hash histories are UNKNOWN_IN_INDEX_COVERAGE. Reconcile E008,
E1495–97, E1592/E1632, E1939 and E1953–56. The source scope
contains no raw transcription, images, protected material,
other witness, published examples, source frequencies or
outside bodies. All earlier exact pass limits remain closed.

Use the exact E1956 same-page fitted conditional marginal P
for each eligible fixed-half, width, role and held parity.
Its same-page donor lines lie outside those targets. Actual
familiar status and one fixed half are supplied. Targets
for the envelope are two or more signs wide, familiar and
have the same complete fixed half, width and role. Both slots
are on different literal lines of the same held parity.
Keep both witnesses, directions and all original page dispositions.
Sum the selected repeat contribution over all-width cross-line
opportunities on those same held sides, as in E1955.

## Exact pair and static bounds

Let C be the sum of squared P(b) across all candidate identities.
Independence gives a total match probability of C. Set the new
diagonal joint probability to t P(b)^2 for some t at least one.
This raises the rate while preserving all conditional identity
ratios. Both joint marginals must be exactly P.

The off-diagonal residual for identity b is P(b)−t P(b)^2.
These residuals must be nonnegative. The largest must be no
greater than half their total, since every off-diagonal pair of
slots connects distinct identities. This latter condition is
also sufficient for symmetric joint probabilities. Lay the
residual masses as intervals around a circle and pair points
half a circumference apart. An interval no longer than half
the total cannot meet its own shifted interval except at a
zero-mass endpoint. The shift gives each interval its exact
residual marginal and preserves symmetry.

The largest t therefore equals the minimum of 1/max P and
(1−2 P(b))/(C−2 P(b)^2) for all identities with a positive
denominator. Bounds in the other direction already hold at
independence and remain satisfied as t grows. The exact dyad
repeat ceiling is t C. It need not be jointly attainable
for all page pairs at once.

For a static latent spelling law Q with mean P, slots are
independent conditional on the same Q in their shape. The
squared repeat constraint requires Var(Q_b)=(t−1) P(b)^2.
Centered variations sum to zero. Taking their L2 norms gives
P(b) at most the sum of P of all other identities if t>1.
Therefore when any P(b)>1/2 the static model must keep the
independent repeat rate. Else use the dyad ceiling as a
generous static upper bound without an attainability claim.
Allow the rate change to vary by shape and page, with no
parameter fit. This flexibility strengthens a shortage
against the ceiling.

## Frozen decision

Require at least 200 eligible pair opportunities across
20 physical groups in each view and orientation in shapes
where max P exceeds one half and dyad capacity exceeds the
independent rate. Those shapes genuinely distinguish the
bounds. Preserve all original opportunities and exclusions.

Evaluate observed-minus-expected independent rates and
observed-minus-ceiling residuals for both alternatives. Rates
use equal physical-group weights per thousand original
within-parity cross-line pairs. A ceiling is short if mean
and every leave-one-group residual exceed +1 and the lower
95% endpoint is above zero. Use 2,000 fixed-group draws at
seed 1957000 plus 100 per witness, 20 per orientation and
contrast offset. Report the contribution from dominant
shapes on the same denominator as a diagnostic.

DYAD_AND_LATENT_SHORTAGE requires both shortage conjunctions.
LATENT_SHORTAGE requires only the static shortage conjunction.
Other assessed results are OPEN. Support failure is
UNASSESSABLE. An open upper bound does not construct a
whole-page law, and the result says nothing about models
that change the relative identities or one-slot marginals.

## Qualification and limits

Verify exact pair diagonals, a realizable off-diagonal
witness, explicit binary/uniform/dominant controls, and the
separate full invented phases. Compare all current eligible,
observed and expected independent E1956 anchors. Per phase
hard caps 600 seconds, 512 MiB, 4 MiB output and 1 MiB progress.
Journal the two reads and flush per group. Preserve any
partial output, retire unused passes and do not retry.
