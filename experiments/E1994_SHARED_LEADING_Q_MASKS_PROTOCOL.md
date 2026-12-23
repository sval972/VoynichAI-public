# E1994 — Do repeated bases share leading-q marks?

## Question

If the same stripped lettering is reused across line roles, two
explicit production rules predict different complete q patterns.
One emits the mark independently at each slot using its ordinary
base, role and preceding ending. Another often applies the same
latent preference to every reuse of the base in that held part.
These models allocate exactly the same one-slot mark probabilities.
They differ in which patterns they predict across copies. The
test supplies the remaining spelling, so it cannot identify words
or explain how the underlying bases were generated.

E1109 establishes a preceding-y context effect under equal base,
page and role. E1110 leaves same-line mark clustering unresolved.
E1112's new complete-word factorization gains no reliable forecast
advantage. E1793–94 show pooled recurrence can survive stripping
one leading q. E1833 supplies and contrasts successor donors.
None compares the complete q mask at actual repeated remaining
spellings across line roles with the marginals and neighbor
information matched. Use the E1109 TRAIN result only for the
specified twofold odds control.

## Inputs and comparable complete masks

One new producer and one auditor on E008 strict TRAIN
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Record literal SHA history and manually reconcile E008, E1109,
E1110, E1793, E1971, E1972 and E1992 before registration.
No raw, external, image, prior output payload, historical or
protected access. Separate ZL and IT sources.

Use the original E1972 line/parity and split frame and opposite-
parity familiar donor slots. Freeze the first, interior and final
role assignments. Within a held page-parity, remove exactly one
leading q, keeping no-q spelling and the marked spelling of the
same base. Exclude q alone, doubled-leading q and bases for
which both forms are not independently familiar to the other-fold
fit. All masks use one deterministic earliest occurrence per base
per original line by index, then require at least two differing
roles on distinct lines for that base. Selection uses only actual
remaining spelling, role, indices and training support, never
the actual mark label. Other q-eligible and excluded rows recorded
in support tables. Do not fit from held target mark labels.

For each retained slot take the ratio of E1971's fixed role
local q probabilities for the two complete forms. Double the
q odds if the actual immediately preceding word on the same
line ends in y. An absent predecessor is recorded separately
and receives multiplier one. The supplied predecessor ending
is invariant to the leading-q mask. Do not supply actual target
widths. Both rivals use the resulting exact probability p_i of
a q at slot i. This is a fixed nuisance adjustment motivated
by E1109, not a fit or a claim that the historical odds were two.

INDEPENDENT draws the q mask as a product of Bernoulli probabilities.
A shared threshold model draws U uniformly on [0,1] for the base
and sets each mark to 1[U < p_i]. Its probability of a mask is
max(0, min positive p_i − max negative p_i), with endpoint defaults
1 and 0. It has the same exact p_i marginal. The threshold gives
for each pair E[M_i M_j] = min(p_i,p_j) instead of p_i p_j.

SHARED_MIX independently chooses threshold or independent emission
per base family conditional on one unknown rate rho for the held
physical group and parity direction. Integrate rho over a fixed
uniform prior. There is no estimated activation, threshold or
held tuning. The integrated model remains normalized and preserves
every p_i. Score each parity direction as a joint conditional
forecast over all its families in a group, with the other direction
supplied as donor context. Aggregate their two conditional scores
descriptively. This does not assert a coherent probability for
both mutually supplying directions together.

## Frozen outcomes and checks

Require 200 retained informative marks in at least 20 physical
groups in each witness. Report capacity for genuine different-role
pairs and track distinct bases and exclusions. Both complete mask
probabilities score every retained mark in each directed cohort.
Use equal physical group weighting of bits per mark; 2,000 group
resamples, all one-group deletions and a .02-bit practical margin
in both views. If neither beats the other, report OPEN. Report
support failures without increasing the domain.

Compare the mean observed assigned cross-role product
(M_i−p_i)(M_j−p_j) to the expectations 0 and
.5*(min(p_i,p_j)−p_i p_j). Use all eligible distinct-line
cross-role pair opportunities and a prespecified .02 practical
covariance margin. A positive excess supports dependent marking
only at this fixed mask and marginal scope. A score gain does
not establish an adequate absolute rate or a historical prefix.

Compute normalized Bernstein integration in log space and independent
coefficient accumulation in the auditor. Source-free checks cover
extreme incompatible masks, exact exhaustive normalization, donor
and predecessor invariance, planted separate and shared outcomes,
original roles and a full supported paired run. Native passes
serial, per-group checkpoints, 600 seconds and 512 MiB each, 4 MiB
uncompressed result per phase. Preserve failed scopes and retire
unopened passes without recovery. Verify new outputs only.
