# E1995 — Do repeated remainders share one opening sign?

## Question and scope

Two models have the same probability for every possible first
sign at a given slot. The first chooses each sign independently.
The second can emit one common sign across the same recorded
remainder on different lines. This distinction matters if exact
word recurrence reflects reuse of the complete spelling, beyond
a recurrent remainder with contextual assignment of its first sign.

E1930–31 detect a physical line-onset effect with known neighbor
features. E1955–62 forecast word parts or complete forms with page
memory and have remaining recurrence gaps. E1781 fixes the
location of pooled edit events and stays open. None scores this
complete categorical first-sign vector at an actual common
remainder under both a local contextual fresh choice and a
coherent shared choice. E1994 had a serialization failure for a
different binary addition event. Its closed scope and original
failure are preserved.

One new producer and one auditor on strict TRAIN from E008 at
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Run literal history and manually reconcile it with E008, E1931,
E1955, E1962, E1971, E1972 and E1994. No other input body, raw,
outside source, historical, image or protected access. Keep
ZL and IT separate. The first-sign unit is literal EVA codepoint.

## Same information for both forecasts

Retain the E1972 line, page and opposite-parity geometry and
E1971's other-fold vocabulary and BOTH_LOCAL word-law fit. The
opposite parity supplies familiar complete donor words. The
target supplies its actual role, its familiar status and all
codepoints but the first. This implicitly supplies word width.
At length two or more, retain remainders with at least two
familiar possible first signs in the fitting vocabulary. Keep
the earliest occurrence by word index per original line per
remainder. A family requires at least two different line roles.
Do not use the observed first sign for selection beyond the
supplied familiar status. Record excluded strata and identities.

For each allowed first sign a and remainder t use the local
probability of a+t, normalized over that remainder. At a
noninitial slot with a predecessor of at least three signs,
use a separate other-fold reference for the actual first
pair. Fit the unconditional pair frequencies at original
role and both exact widths with mass 20 on a uniform pair
prior. Apply one further mass-20 update at the same features
plus the predecessor's last two signs. Reweight each a by
the updated divided by the unconditional first-pair probability
for a followed by the known first sign of t, then normalize
again. Record no correction at first words or unavailable
predecessor contexts where two ending signs cannot be supplied independently. The E1931 endpoint and widths
motivate this common nuisance control. No cross-break context
is supplied. Earlier in-line endings are unchanged by any
scored first sign because a supplied predecessor's last two signs do not include its hidden first sign.
Pack positive conditional probabilities identically for both
models at 10^12 units, with a bounded transfer if rounded zero.

## Complete conditional models

INDEPENDENT predicts a product over all supplied family slots.
Let p_i(a) be the exact packed probability at slot i. The
common component C(a)=min_i p_i(a) has mass B=sum_a C(a). In
the coherent sharing arm, choose sign a for every slot with
probability C(a). With remaining probability 1−B, draw each
sign independently from its normalized residual p_i−C. The
law is defined at B=0 and B=1. It preserves every p_i, and
attains the maximum possible probability B of all first signs
agreeing. It remains a conditional spelling model on supplied
remainders, with no physical or semantic assertion.

SHARED_MIX integrates a fixed uniform prior over the proportion
of families using that common block in each physical group
and directed parity. Per-family states are otherwise independent.
Compute the normalized predictive score for a complete direction
with other-parity donors supplied. Summing direction summaries
does not give one joint law for both observing directions.
No activation is estimated or selected from held signs.

## Verdict and execution limits

Each witness needs 200 scored first signs in 25 physical groups,
at least 5,000 familiar cross-line opportunities in the original
unfiltered frame, and 100 retained cross-role within-remainder
pair opportunities in 20 groups. Keep 183 page rows and 252
held parities before projection. At adequacy report equal-group
log-score gain of SHARED_MIX over INDEPENDENT, .02 bits per sign,
2,000 group draws and all single-group deletions. A winner needs
both point and deletions beyond the margin and matching signs
from both group ranges and witnesses. If support fails, no
scores or rate inference determine a verdict.

In the same groups, check equality of first signs at differing
roles, using all eligible within-family pairs. Both models predict
the same individual probabilities; the block's exact pair
expectation is B plus the residual product term, integrated with
mean activation .5 in SHARED_MIX. Rate adequacy uses ±5 matches
per thousand with range and deletion checks. These fixed rate
tests cannot override a complete-score result. Keep tied,
same-role-only and unassessable cases visible.

Freeze known-answer tests for marginal preservation, exact
normalized categorical vectors, predecessor context, and both
independent and shared synthetic effects. Verify both complete
invented phases. Add a size test with heterogeneous denominators
beyond E1994's failed output limit. Sum bounded outward integer
contributions and report their conservative endpoints. Keep
log-likelihood integration bounded in log space and verify with
an independent coefficient calculation. New local passes serial,
group checkpoints, 600 seconds and 512 MiB each, 4 MiB result
cap. Preserve any original partials and retire unused passes on
failure. Final verification reads new output receipts, without
opening the source again.
