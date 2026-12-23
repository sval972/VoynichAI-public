# E1969 - Separate sharing within donor-present and donor-absent word categories

## In plain language

When the page model shared word preferences, it recovered the
wrong mix of repeats. We separated familiar words already seen
in the donor lines from familiar words missing there. The new
models keep each word's individual probability and let words
share a spelling within their own category. Each transcription
can match both repeat rates if the categories share by different
amounts. Neither can do that at one common strength. The same
two strengths also cannot fit both full transcriptions.
Removing one group from ZL makes a common pair of strengths
possible. Next fit the two strengths on other groups and test
whether a page-wide shared identity or a less concentrated state
predicts withheld sequences better at the same repeat rates.

## Frozen evidence

**DONOR_MEMBERSHIP_CAPACITY_SPLIT_EXCLUDED** across the two full
witness panels sharing both parameters. Each full witness alone
is SPLIT_ONLY. The model draws membership independently at each
slot and preserves E1962's complete-word probabilities. β values
control within-category sharing on [0,1].

| Witness | Feasible absent β projection | Feasible present β projection | Both equal |
| --- | ---: | ---: | --- |
| ZL EVA | [.05939,.08863] | [.17464,.40766] | Excluded |
| IT EVA | [.02021,.05931] | [.06870,.21045] | Excluded |

These projections summarize guaranteed polygons and cannot be
combined by selecting any corners independently. The joint
outward polygon has zero vertices. One of 72 one-group deletions
changes the joint decision to SPLIT_ONLY, omitting f36 from ZL.
Within a witness, three IT deletions and one ZL deletion make a
single common strength feasible. The remaining 68 still require
separate strengths. The model changes the allocation of recurring
identities without changing the fraction of slots that use either
category in expectation.

A descriptive numerical calculation using the recorded central
coefficients puts the smallest common tolerance across all four
full-view rate targets at about 2.116 per thousand. The frozen
criterion is ±1. This diagnostic is separate from the exact
inward and outward region decisions.

## Verification and limits

Both archives agree at freeze 15500562e4. ZL/IT original scope is
87/96 page records and 100/152 held parts, 3,732/11,104 familiar
positions, and 99,015/730,204 cross-line opportunities. Observed
repeat categories and independent rate means match the published
E1967 references. Both support categories clear 200 opportunities
and 25 groups in each view. Native producer runs in 23.8 seconds,
auditor in 23.8 seconds, each about 99 MiB peak. Two E008 strict
TRAIN passes close. The previously closed E1967 aggregate scope
was not reopened, and no protected, raw, historical, image or
external material entered.

These are rate-existence regions within typed TRAIN, with genuine
sensitivity to group admission. They use actual donors, widths,
roles and off-fold familiarity. Feasibility gives neither a held
forecast nor an explanation of how the manuscript was written.
No language, meaning or certified breakthrough follows.

[Protocol](../experiments/E1969_DONOR_MEMBERSHIP_CAPACITY_PROTOCOL.md) |
Closure
